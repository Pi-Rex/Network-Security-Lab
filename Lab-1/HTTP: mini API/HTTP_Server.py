from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import json
import re
import threading


# Shared storage for notes
notes = {}
next_id = 1
notes_lock = threading.Lock()


class MyHandler(BaseHTTPRequestHandler):

    # Send a JSON response
    def send_json(self, status, data):
        body = json.dumps(data).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()

        self.wfile.write(body)

    # Send an error response
    def send_error_json(self, status, message):
        self.send_json(status, {"error": message})

    # GET requests
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        # GET /
        if path == "/":
            self.send_response(200)
            self.send_header("Content-Length", "2")
            self.end_headers()
            self.wfile.write(b"OK")

        # GET /echo?msg=<text>
        elif path == "/echo":
            params = parse_qs(parsed.query, keep_blank_values=True)
            msg = params.get("msg", [""])[0]

            self.send_json(200, {"msg": msg})

        # GET /notes/<id>
        elif path.startswith("/notes/"):
            note_id = path[len("/notes/"):]

            if not re.fullmatch(r"\d+", note_id):
                self.send_error_json(404, "Note not found")
                return

            note_id = int(note_id)

            with notes_lock:
                note = notes.get(note_id)

            if note is None:
                self.send_error_json(404, "Note not found")
            else:
                self.send_json(200, {
                    "id": note_id,
                    "text": note
                })

        else:
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()

    # POST requests
    def do_POST(self):
        global next_id

        parsed = urlparse(self.path)

        if parsed.path != "/notes":
            self.send_error_json(404, "Not found")
            return

        # Check Content-Type
        content_type = self.headers.get("Content-Type", "")
        content_type = content_type.split(";")[0].strip().lower()

        if content_type != "application/json":
            self.send_error_json(415, "Unsupported Media Type")
            return

        # Read request body
        try:
            content_length = int(self.headers.get("Content-Length", ""))
            if content_length < 0:
                raise ValueError

            body = self.rfile.read(content_length)

            if len(body) != content_length:
                raise ValueError

            data = json.loads(body)

        except (ValueError, UnicodeDecodeError, json.JSONDecodeError):
            self.send_error_json(400, "Invalid JSON")
            return

        # Validate JSON structure
        if not isinstance(data, dict):
            self.send_error_json(400, "Invalid JSON")
            return

        if not isinstance(data.get("text"), str):
            self.send_error_json(400, "Missing or invalid text")
            return

        # Store note
        with notes_lock:
            note_id = next_id
            next_id += 1

            notes[note_id] = data["text"]

        self.send_json(201, {"id": note_id})

    # DELETE requests
    def do_DELETE(self):
        parsed = urlparse(self.path)

        if not parsed.path.startswith("/notes/"):
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()
            return

        note_id = parsed.path[len("/notes/"):]

        if not re.fullmatch(r"\d+", note_id):
            self.send_error_json(404, "Note not found")
            return

        note_id = int(note_id)

        with notes_lock:
            if note_id not in notes:
                self.send_error_json(404, "Note not found")
                return

            del notes[note_id]

        # 204 responses must not contain a body
        self.send_response(204)
        self.end_headers()

    # Unsupported methods
    def handle_unsupported_method(self):
        path = urlparse(self.path).path

        if path == "/notes" or path.startswith("/notes/"):
            self.send_response(405)
            self.send_header("Allow", "POST, GET, DELETE")
            self.send_header("Content-Length", "0")
            self.end_headers()
        else:
            self.send_response(404)
            self.send_header("Content-Length", "0")
            self.end_headers()

    def do_PUT(self):
        self.handle_unsupported_method()

    def do_PATCH(self):
        self.handle_unsupported_method()

    def do_OPTIONS(self):
        self.handle_unsupported_method()


# Start server
server = ThreadingHTTPServer(("0.0.0.0", 8080), MyHandler)

print("Server running on port 8080")

try:
    server.serve_forever()
except KeyboardInterrupt:
    print("\nServer stopped")
    server.server_close()