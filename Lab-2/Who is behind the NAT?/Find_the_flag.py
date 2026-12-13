
#==============================================================
#====================== FIND THE FLAG =========================
#==============================================================

# This code retrieve the flag using the SYN signature. 

# ============================================================
# LIBRARIES
# ============================================================

from scapy.all import rdpcap, IP, IPv6, TCP
import re


# ============================================================
# CONFIGURATION
# ============================================================

PCAP_FILE = "Punto1/capture-5.pcap" # file path

TARGET_REQUEST = b"POST /admin/login" 

#=============================================================
# FUNCTIONS 
#=============================================================

# Retrieves the initial ttl
def get_initial_ttl(packet):

    if IP in packet:
        observed_ttl = packet[IP].ttl

    elif IPv6 in packet:
        observed_ttl = packet[IPv6].hlim

    else:
        return None

    return observed_ttl

# Identifies TCP connections
def get_connection_key(packet):

    ip = packet[IP] if IP in packet else packet[IPv6]
    tcp = packet[TCP]

    return (
        ip.src,
        ip.dst,
        tcp.sport,
        tcp.dport
    )

# Extracts the TCP SYN fingerprint
def extract_syn_signature(packet):

    if TCP not in packet:
        return None

    tcp = packet[TCP]
    flags = int(tcp.flags)

    # Initial SYN: SYN=1, ACK=0
    if not (flags & 0x02) or (flags & 0x10):
        return None

    mss = None
    window_scale = None
    options_order = []

    for name, value in tcp.options:

        if name == "MSS":
            mss = value
            options_order.append("MSS")

        elif name == "WScale":
            window_scale = value
            options_order.append("WS")

        elif name == "SAckOK":
            options_order.append("SACK")

        elif name == "Timestamp":
            options_order.append("Timestamp")

        elif name == "NOP":
            options_order.append("NOP")

        elif name == "EOL":
            options_order.append("EOL")

        else:
            options_order.append(f"OTHER({name})")

    return {
        "initial_ttl": get_initial_ttl(packet),
        "observed_ttl": (
            packet[IP].ttl if IP in packet else packet[IPv6].hlim
        ),
        "window_size": tcp.window,
        "mss": mss,
        "window_scale": window_scale,
        "options_order": tuple(options_order)
    }

# Compares two fingerprints
def compare_signatures(anchor, candidate):

    fields = [
        "initial_ttl",
        "window_size",
        "mss",
        "window_scale",
        "options_order"
    ]

    matches = {} # {field1: True, field2: False, ...}

    for field in fields:

        matches[field] = (
            anchor[field] == candidate[field]
        )

    matching_fields = sum(matches.values()) # True=1, False=0

    similarity = matching_fields / len(fields) * 100

    return similarity #, matches

# Reconstructs TCP streams
def reconstruct_tcp_stream(segments):
    """
    Reconstruct a TCP byte stream from (sequence_number, payload)
    segments. Returns None if a sequence gap is detected.
    """

    segments = sorted(segments, key=lambda x: x[0])

    stream = bytearray()
    expected_seq = None

    for seq, payload in segments:

        if not payload:
            continue

        if expected_seq is None:
            expected_seq = seq

        if seq > expected_seq:
            return None  # Missing TCP data

        if seq + len(payload) > expected_seq:
            overlap = expected_seq - seq
            stream.extend(payload[overlap:])
            expected_seq = seq + len(payload)

    return bytes(stream)

# Extracts HTTP requests
def extract_http_requests(stream):
    """
    Extract HTTP request headers from a reconstructed TCP stream.
    Handles Content-Length when present.
    """

    requests = []
    position = 0

    while position < len(stream):

        header_end = stream.find(b"\r\n\r\n", position)

        if header_end == -1:
            break

        header_block = stream[position:header_end]

        lines = header_block.split(b"\r\n")

        # Check that this looks like an HTTP request.
        if not lines or not re.match(
            rb"^[A-Z]+\s+\S+\s+HTTP/\d\.\d$",
            lines[0]
        ):
            position = header_end + 4
            continue

        headers = {}

        for line in lines[1:]:

            if b":" not in line:
                continue

            name, value = line.split(b":", 1)

            headers[name.decode(
                "latin-1"
            ).strip().lower()] = value.decode(
                "latin-1"
            ).strip()

        requests.append({
            "request_line": lines[0].decode("latin-1"),
            "headers": headers
        })

        # Skip the HTTP body to locate the next request.
        content_length = int(headers.get("content-length", 0))

        position = header_end + 4 + content_length

    return requests

# Extracting the X-Trace fragments
def extract_trace_piece(request):
    """
    Extract X-Trace: n-xxxxxx from an HTTP request.
    """

    value = request["headers"].get("x-trace")

    if value is None:
        return None

    match = re.fullmatch(r"([1-8])-([0-9a-fA-F]{6})", value)

    if not match:
        return None

    return {
        "number": int(match.group(1)),
        "hex": match.group(2).lower()
    }

#------------------------------

# Collects all connections
def collect_connections(packets):

    connections = {}

    for packet in packets:

        if TCP not in packet:
            continue

        if IP not in packet and IPv6 not in packet:
            continue

        key = get_connection_key(packet)

        if key not in connections:
            connections[key] = {
                "syn": None,
                "signature": None,
                "segments": [],
                "requests": []
            }

        connection = connections[key]

        signature = extract_syn_signature(packet)

        if signature is not None and connection["syn"] is None:
            connection["syn"] = packet
            connection["signature"] = signature

        payload = bytes(packet[TCP].payload)

        if payload:
            connection["segments"].append(
                (int(packet[TCP].seq), payload)
            )

    # Reconstruct each connection's client-to-server stream.
    for key, connection in connections.items():

        if connection["syn"] is None:
            continue

        stream = reconstruct_tcp_stream(
            connection["segments"]
        )

        if stream is None:
            connection["stream_incomplete"] = True
            continue

        connection["stream_incomplete"] = False
        connection["requests"] = extract_http_requests(stream)

    return connections

#-------------------------

# Finds the anchor connection
def find_anchor(connections):

    for key, connection in connections.items():

        for request in connection["requests"]:

            if request["request_line"].startswith(
                "POST /admin/login "
            ):

                return key, connection

    return None, None

# Finds the other connections from the same PC
def find_anchor_pc_connections(connections, anchor_connection):

    anchor_signature = anchor_connection["signature"]

    matching_connections = {}

    for key, connection in connections.items():

        if connection["signature"] is None:
            continue

        score = compare_signatures(
            anchor_signature,
            connection["signature"]
        )

        # Exact match on all five characteristics.
        if score == 100:
            matching_connections[key] = connection

    return matching_connections

#-------------------------

# reconstructs the FLAG
def reconstruct_token(matching_connections):

    pieces = {}

    print("\nX-TRACE PIECES")
    print("=" * 60)

    for key, connection in matching_connections.items():

        for request in connection["requests"]:

            piece = extract_trace_piece(request)

            if piece is None:
                continue

            number = piece["number"]
            value = piece["hex"]

            print(
                f"Connection {key}: "
                f"piece {number} = {value}"
            )

            if number in pieces:

                if pieces[number] != value:
                    print(
                        f"WARNING: conflicting values for piece {number}: "
                        f"{pieces[number]} and {value}"
                    )

                    return None

            else:
                pieces[number] = value

    # Check that all eight pieces are present.
    missing = [
        number for number in range(1, 9)
        if number not in pieces
    ]

    if missing:

        print("\nMissing pieces:", missing)
        return None

    # Sort pieces by their sequence number.
    ordered_pieces = [
        pieces[number] for number in range(1, 9)
    ]

    token = "".join(ordered_pieces)

    print("\nORDERED PIECES")
    print("=" * 60)

    for number, value in enumerate(ordered_pieces, start=1):
        print(f"{number}: {value}")

    print("\nRECONSTRUCTED TOKEN")
    print("=" * 60)
    print(token)
    print("Length:", len(token))

    return token



#--------------
# Program
#--------------

def main():

    print("Reading PCAP:", PCAP_FILE)

    packets = rdpcap(PCAP_FILE)

    print("Total packets:", len(packets))

    # --------------------------------------------------------
    # Collect connections
    # --------------------------------------------------------

    connections = collect_connections(packets)

    print("Connections identified:", len(connections))

    # --------------------------------------------------------
    # Find anchor
    # --------------------------------------------------------

    anchor_key, anchor_connection = find_anchor(connections)

    if anchor_connection is None:

        print("\nAnchor connection not found.")
        print("Check whether HTTP is visible in the capture.")
        return

    print("\nANCHOR CONNECTION")
    print("=" * 60)
    print(anchor_key)

    anchor_signature = anchor_connection["signature"]

    print("\nANCHOR SYN SIGNATURE")

    for field, value in anchor_signature.items():
        print(f"{field:<20}: {value}")

    # --------------------------------------------------------
    # Find connections with the anchor signature
    # --------------------------------------------------------

    matching_connections = find_anchor_pc_connections(
        connections,
        anchor_connection
    )

    print("\nCONNECTIONS WITH ANCHOR SIGNATURE")
    print("=" * 60)

    for key in matching_connections:
        print(key)

    print(
        "\nNumber of candidate connections:",
        len(matching_connections)
    )

    # --------------------------------------------------------
    # Extract and reconstruct token
    # --------------------------------------------------------

    token = reconstruct_token(matching_connections)

    if token is not None:

        print("\nFLAG:")
        print(f"netsec{{{token}}}")


if __name__ == "__main__":
    main()

