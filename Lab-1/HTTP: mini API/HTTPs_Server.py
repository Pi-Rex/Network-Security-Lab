from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler # Implements the HTTP server and handles HTTP requests
import ssl # Provides TLS/HTTPS encryption and certificate authentication
import json # Converts Python objects into JSON and parses JSON requests
import secrets # Converts Python objects into JSON and parses JSON requests
from http.cookies import SimpleCookie # Parses cookies received from HTTP clients
import threading # Allows the two servers to run concurrently

# FILE PATH
CAFILE = "ca.crt"
CERTFILE = "server.crt"
KEYFILE = "server.key"

# Shared session storage
sessions = {}


class RequestHandler(BaseHTTPRequestHandler):

    # Send a json response to the client.
    # Accept three parameters:
        # status: HTTP status code, such as 200, 400 or 401;
        # data: Python object that will be converted into JSON;
        # extra_headers: optional additional HTTP headers.
    def send_json(self, status, data, extra_headers=None):
        body = json.dumps(data).encode("utf-8") # convert python data into json and then converts the string into bytes

        self.send_response(status) # Send the HTTP status
        self.send_header("Content-Type", "application/json") # Tells the client that the response body contains JSON
        self.send_header("Content-Length", str(len(body))) # Specifies the length of the response body in bytes

        # This allows you to add headers that are not always required
        if extra_headers:
            for name, value in extra_headers:
                self.send_header(name, value)

        self.end_headers() # indicates that all response headers have been written
        self.wfile.write(body) # transmits the response body

    # When the client sends GET 
    def do_GET(self):

        # GET /
        if self.path == "/": # Checks whether the requested resource is the root of the server
            body = b"Hello from HTTPS server!"

            self.send_response(200) # Sends the status code 200
            self.send_header("Content-Type", "text/plain") # Indicates that the response contains plain text
            self.send_header("Content-Length", str(len(body))) # Specifies the number of bytes in the response
            self.end_headers() # indicates that all response headers have been written
            self.wfile.write(body) # transmits the response body

        # GET /me
        elif self.path == "/me":

            # Extract the cookie
            cookie = SimpleCookie()
            cookie.load(self.headers.get("Cookie", "")) # Retrieves the Cookie HTTP header

            # Check whether the cookie exists
            if "session" not in cookie:
                self.send_json(401, {"error": "Unauthorized"})
                return

            # Retrieve the session ID
            session_id = cookie["session"].value

            # Check whether the session is valid
            if session_id not in sessions:
                self.send_json(401, {"error": "Unauthorized"})
                return

            # Retrieve the username
            username = sessions[session_id]

            # Send the response
            self.send_json(200, {"user": username})

        # Unknown GET endpoints
        else:
            self.send_json(404, {"error": "Not Found"})
    
    # When the client sends POST
    def do_POST(self):

        # POST /login
        if self.path == "/login":

            # Read the request body
            try:
                content_length = int(self.headers.get("Content-Length", 0)) # Read Content-Length
                body = self.rfile.read(content_length) # Read the request body
                data = json.loads(body) # Parse the JSON

            # Handle invalid JSON
            except (ValueError, json.JSONDecodeError):
                self.send_json(400, {"error": "Bad Request"}) # responds with 400 Bad Request
                return

            # Verify the JSON structure
            if not isinstance(data, dict):
                self.send_json(400, {"error": "Bad Request"})
                return

            # Extract username and password
            username = data.get("user")
            password = data.get("password")

            # Checks that both values are strings
            if not isinstance(username, str) or not isinstance(password, str):
                self.send_json(400, {"error": "Bad Request"})
                return

            # Authenticate the user
            if password != "netsec":
                self.send_json(401, {"error": "Unauthorized"})
                return

            # Generate a random session ID
            session_id = secrets.token_urlsafe(32)

            # Store the session
            sessions[session_id] = username

            # Create the session cookie
            cookie = (
                f"session={session_id}; "
                "Path=/; "
                "Secure; "
                "HttpOnly; "
                "SameSite=Strict"
            )
            # Send the successful login response
            self.send_json(
                200,
                {"message": "Login successful"},
                [("Set-Cookie", cookie)]
            )

        else:
            self.send_json(404, {"error": "Not Found"})


class ClientCertificateHandler(BaseHTTPRequestHandler):

    # When the client sends GET
    def do_GET(self):

        # Handle GET /whoami
        if self.path == "/whoami":

            # Retrieve the certificate authenticated during TLS handshake
            cert = self.connection.getpeercert()

            # Check whether a certificate exists
            if not cert:
                self.send_error(401, "Client certificate required")
                return

            # Extract the Common Name (CN)
            common_name = None

            for item in cert.get("subject", ()): # Retrieves each group of subject attributes
                # Examines each attribute in the current group.
                for key, value in item: 
                    if key == "commonName":
                        common_name = value
                        break
                # exits the outer loop once the Common Name has been found
                if common_name:
                    break
            # Check whether the CN exists
            if not common_name:
                self.send_error(400, "Certificate has no Common Name")
                return

            # Return the CN as plain text
            body = common_name.encode("utf-8")

            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()

            self.wfile.write(body)

        # Unknown endpoints
        else:
            self.send_error(404, "Not Found")


# Is responsible for creating the HTTPS server that requires client certificate authentication.
def create_mtls_server():

    # Define the server address
    server_address = ("0.0.0.0", 8444)

    # Create the HTTP server
    httpd = ThreadingHTTPServer(server_address, ClientCertificateHandler)

    # Configure TLS
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)

    # Use the same server certificate as port 8443
    context.load_cert_chain(
        certfile=CERTFILE,
        keyfile=KEYFILE
    )

    # Configure the trusted CA
    # Trust only certificates signed by the course CA
    context.load_verify_locations(cafile=CAFILE)

    # Require a valid client certificate
    context.verify_mode = ssl.CERT_REQUIRED

    # Wrap the server socket
    httpd.socket = context.wrap_socket(
        httpd.socket,
        server_side=True
    )

    return httpd # Returns the configured server object

# Creating the standard HTTPS server
def create_https_server():

    # Create the server
    server_address = ("0.0.0.0", 8443)
    httpd = ThreadingHTTPServer(server_address, RequestHandler)

    # Configure TLS
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER) # Creates a new TLS context
    context.load_cert_chain( # Loads the same server certificate and private key used by the mTLS server
        certfile=CERTFILE,
        keyfile=KEYFILE
    )

    # Wrap the socket
    httpd.socket = context.wrap_socket(
        httpd.socket,
        server_side=True
    )

    return httpd # Returns the configured HTTPS server


def main():

    # Create both servers
    server_8443 = create_https_server()
    server_8444 = create_mtls_server()

    print("HTTPS server listening on port 8443...")
    print("Mutual TLS server listening on port 8444...")

    # Run both servers concurrently
    thread1 = threading.Thread(
        target=server_8443.serve_forever,
        daemon=True
    )

    thread2 = threading.Thread(
        target=server_8444.serve_forever,
        daemon=True
    )

    thread1.start()
    thread2.start()

    try:
        thread1.join()
        thread2.join()
    
    # Shut down the server with ctrl+c 
    except KeyboardInterrupt:
        print("Shutting down servers...")
        server_8443.shutdown()
        server_8444.shutdown()

        server_8443.server_close()
        server_8444.server_close()

# start the program
if __name__ == "__main__":
    main()
