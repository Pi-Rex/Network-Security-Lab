from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import threading

# Shared state: both access paths use this same variable.
last_token = ""
token_lock = threading.Lock()


class RequestHandler(BaseHTTPRequestHandler):

    

    def do_GET(self):
        print(f"Received {self.command} request: {self.path}")
        global last_token

        if self.path == "/":
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"OK")

        elif self.path == "/claim":

            with token_lock:
                token = last_token

            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(token.encode("utf-8"))))
            self.end_headers()
            self.wfile.write(token.encode("utf-8"))

        else:
            self.send_error(404)

    def do_POST(self):

        print(f"Received {self.command} request: {self.path}")

        global last_token

        if self.path == "/claim":

            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)

            token = body.decode("utf-8")

            with token_lock:
                last_token = token

            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"OK")

        else:
            self.send_error(404)


if __name__ == "__main__":

    server = ThreadingHTTPServer(
        ("0.0.0.0", 8090),
        RequestHandler
    )

    print("HTTP server listening on port 8090")

    try:
        server.serve_forever()

    # Stop the server with Ctrl+C 
    except KeyboardInterrupt:
        print("\nServer interrupted by user.")

    finally:
        server.server_close()
        print("Server closed.")
