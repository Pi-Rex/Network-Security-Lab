import asyncio # Manages asynchronous tasks and the HTTP/3 server
import ssl # Configures TLS encryption for HTTPS
import threading # Runs the HTTPS server in a separate thread

from http.server import HTTPServer, BaseHTTPRequestHandler # Implements the classic HTTP server
import hashlib # Calculates SHA-256 hashes

# Implements QUIC and HTTP/3
from aioquic.asyncio import serve, QuicConnectionProtocol
from aioquic.h3.connection import H3Connection, H3_ALPN
from aioquic.quic.configuration import QuicConfiguration
from aioquic.h3.events import HeadersReceived, DataReceived

# file path
CERFILE="cert.pem"
KEYFILE="key.pem"

# Stop event
stop_event = threading.Event()

# =====================================================
# HTTPS SERVER (TCP)
# =====================================================

class HTTPSHandler(BaseHTTPRequestHandler):

    protocol_version = "HTTP/1.1" # specifies the HTTP version used in the server's responses

    # GET request
    def do_GET(self):
        # if the endpoint is /
        if self.path == "/":
            body = b"Hello from HTTPS!"

            # send the response
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Alt-Svc", 'h3=":4433"') # It tells the client that the same service is also available using HTTP/3 on UDP port 4433
            self.end_headers()
            self.wfile.write(body)

        # endpoint /proto
        elif self.path == "/proto":
            body = self.request_version.encode("ascii") # It contains the HTTP version extracted from the client's request line

            # send the response
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        # incorrect endpoint
        else:
            body = b"Not Found"

            self.send_response(404)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

# start the https server
def start_https_server():
    # Creating the TCP socket
    server = HTTPServer(("0.0.0.0", 4433), HTTPSHandler) 

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)

    # loads the server certificate and private key
    context.load_cert_chain(
        certfile=CERFILE,
        keyfile=KEYFILE
    )

    context.set_alpn_protocols(["http/1.1"]) # Configuring ALPN

    # Wrapping the socket with TLS
    server.socket = context.wrap_socket(
        server.socket,
        server_side=True
    )

    # Accepting incoming requests and stopping the server
    print("HTTPS server listening on TCP port 4433")

    server.timeout = 0.5

    while not stop_event.is_set():
        server.handle_request()

    server.server_close()

    print("HTTPS server stopped")


# =====================================================
# HTTP/3 SERVER (UDP)
# =====================================================


class HTTP3ServerProtocol(QuicConnectionProtocol):

    MAX_BODY_SIZE = 256 * 1024  # 256 KB # Maximum request body size

    # Initializes the protocol instance 
    # whenever a new QUIC connection is established
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.http = H3Connection(self._quic) # This creates an HTTP/3 connection handler associated with the QUIC connection

        # Independent state for every HTTP/3 stream
        self.requests = {}

    # Sending an HTTP/3 response
    def send_response(self, stream_id, status, body):

        # Sending response headers
        self.http.send_headers(
            stream_id=stream_id,
            headers=[
                (b":status", str(status).encode()),
                (b"content-type", b"text/plain"),
                (b"content-length", str(len(body)).encode()),
            ],
        )

        # Sending the response body
        self.http.send_data(
            stream_id=stream_id,
            data=body,
            end_stream=True,
        )

        # Transmitting QUIC packets
        self.transmit()

    # Processing an HTTP/3 request
    def process_request(self, stream_id):

        # Retrieving the request
        request = self.requests.pop(stream_id, None)

        if request is None:
            return

        # Extracting method and path
        method = request["method"]
        path = request["path"]

        if method == b"GET" and path == b"/":
            self.send_response(
                stream_id, 200, b"Hello from HTTP/3!"
            )

        elif method == b"GET" and path == b"/proto":
            self.send_response(
                stream_id, 200, b"HTTP/3"
            )

        elif method == b"POST" and path == b"/hash":

            # Calculate the SHA-256 digest
            digest = request["hasher"].hexdigest().encode("ascii")

            self.send_response(
                stream_id, 200, digest
            )

        else:
            self.send_response(
                stream_id, 404, b"Not Found"
            )

    # Receiving and processing HTTP/3 events
    def quic_event_received(self, event):

        for http_event in self.http.handle_event(event):

            # Request headers received
            if isinstance(http_event, HeadersReceived):

                method = None
                path = None

                for name, value in http_event.headers:

                    if name == b":method":
                        method = value

                    elif name == b":path":
                        path = value

                stream_id = http_event.stream_id # Retrieves the stream ID

                # Creates independent state for this stream
                self.requests[stream_id] = {
                    "method": method,
                    "path": path,
                    "hasher": hashlib.sha256(),
                    "size": 0,
                }

                # Request might have no body
                if http_event.stream_ended:
                    self.process_request(stream_id)

            # Request body data received
            elif isinstance(http_event, DataReceived):

                stream_id = http_event.stream_id

                request = self.requests.get(stream_id)

                if request is None:
                    continue

                request["size"] += len(http_event.data)

                # Reject bodies larger than 256 KB
                if request["size"] > self.MAX_BODY_SIZE:

                    self.requests.pop(stream_id, None)

                    self.send_response(
                        stream_id, 413, b"Payload Too Large"
                    )
                    continue

                # Update this stream's SHA-256 hash
                request["hasher"].update(http_event.data)

                # Process only when the complete body arrives
                if http_event.stream_ended:
                    self.process_request(stream_id)


# Starting the HTTP/3 server
async def start_http3_server():

    # Configuring QUIC
    configuration = QuicConfiguration(
        is_client=False, # QUIC endpoint acts as a server
        alpn_protocols=H3_ALPN # Specifies the application protocols supported by the server
    )

    # Loading the certificate
    configuration.load_cert_chain(
        certfile=CERFILE,
        keyfile=KEYFILE
    )

    # Start HTTP/3 server
    server = await serve(
        host="0.0.0.0",
        port=4433,
        configuration=configuration,
        create_protocol=HTTP3ServerProtocol
    )

    print("HTTP/3 server listening on UDP port 4433")

    try:
        await asyncio.Future()

    finally:
        # Close UDP server
        server.close()
        print("HTTP/3 server stopped")

# =====================================================
# STARTING BOTH SERVERS
# =====================================================

async def main():

    # Creating the HTTPS thread
    https_thread = threading.Thread(
        target=start_https_server,
        daemon=True
    )

    # Starting the HTTPS thread
    https_thread.start()

    # Running HTTP/3
    try:
        await start_http3_server()

    finally:
        print("\nStopping servers...")

        # Stop HTTPS server
        stop_event.set()

        # Wait for HTTPS thread
        https_thread.join()

        print("All servers stopped")


if __name__ == "__main__":

    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("\nKeyboardInterrupt received.")



