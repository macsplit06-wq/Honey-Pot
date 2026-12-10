
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime, timezone
import json

LOG_FILE = "logs.json"


def log_activity(ip, path, method):
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "source_ip": ip,
        "requested_path": path,
        "method": method
    }

    try:
        with open(LOG_FILE, "r") as file:
            logs = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        logs = []

    logs.append(entry)

    with open(LOG_FILE, "w") as file:
        json.dump(logs, file, indent=4)

    print("Activity recorded:", entry)


class HoneypotHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        log_activity(
            self.client_address[0],
            self.path,
            "GET"
        )

        self.send_response(404)
        self.end_headers()
        self.wfile.write(b"Page not found")

    def do_POST(self):
        log_activity(
            self.client_address[0],
            self.path,
            "POST"
        )

        self.send_response(404)
        self.end_headers()
        self.wfile.write(b"Page not found")


server = HTTPServer(
    ("127.0.0.1", 8080),
    HoneypotHandler
)

print("Honeypot running at http://127.0.0.1:8080")

server.serve_forever()
