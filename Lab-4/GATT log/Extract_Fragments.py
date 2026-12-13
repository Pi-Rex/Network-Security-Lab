import struct

PCAP_FILE = "Task_1//capture-5.pcap"

TARGET_ACCESS_ADDRESS = 0x94C92229
LOG_HANDLE = 0x003B

# Read PCAP
with open(PCAP_FILE, "rb") as f:
    data = f.read()

# Skip PCAP global header
offset = 24

fragments = {}

while offset < len(data):

    # Read packet header
    ts_sec, ts_usec, caplen, origlen = struct.unpack(
        "<IIII", data[offset:offset+16]
    )
    offset += 16

    packet = data[offset:offset+caplen]
    offset += caplen

    # BLE pseudo-header: 10 bytes
    if len(packet) < 16:
        continue

    # Access address
    access_address = int.from_bytes(
        packet[10:14], "little"
    )

    if access_address != TARGET_ACCESS_ADDRESS:
        continue

    # BLE Link Layer header
    ll_header = packet[14]
    llid = ll_header & 0x03

    if llid != 2:
        continue

    # L2CAP header
    l2cap_length = int.from_bytes(packet[16:18], "little")
    cid = int.from_bytes(packet[18:20], "little")

    if cid != 4:
        continue

    # ATT packet
    att = packet[20:20+l2cap_length]

    if len(att) < 3:
        continue

    opcode = att[0]

    # Handle Value Notification
    if opcode != 0x1B:
        continue

    handle = int.from_bytes(att[1:3], "little")

    if handle != LOG_HANDLE:
        continue

    # Notification value
    value = att[3:]

    # First two bytes: sequence number
    seq = int.from_bytes(value[:2], "little")

    # Remaining bytes: text
    text = value[2:]

    # Remove duplicates
    if seq not in fragments:
        fragments[seq] = text

# Print extracted fragments
print("\nEXTRACTED FRAGMENTS")
print("=" * 60)

for seq in sorted(fragments):
    print(seq, fragments[seq])

# Reconstruct log
log = b"".join(
    fragments[seq]
    for seq in sorted(fragments)
)

print("\nRECONSTRUCTED LOG")
print("=" * 60)
print(log.decode("utf-8", errors="replace"))

