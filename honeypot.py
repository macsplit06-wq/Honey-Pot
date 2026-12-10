
from http.server import HTTPServer, BaseHTTPRequestHandler
from datetime import datetime, timezone
import json
import os

LOG_FILE = "logs.json"

# Suspicious paths used for our local testing
SUSPICIOUS_PATHS = [
    "/admin",
    "/login",
    "/config",
    "/backup",
    "/dashboard",
    "/phpmyadmin"
]

# Track requests during the current session
request_counts = {}


def log_activity(ip, path, method):
    request_counts[ip] = request_counts.get(ip, 0) + 1

    suspicious = path.split("?")[0].lower() in SUSPICIOUS_PATHS

    if request_counts[ip] >= 5:
        severity = "HIGH"
    elif suspicious:
        severity = "MEDIUM"
    else:
        severity = "LOW"

    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "source_ip": ip,
        "requested_path": path,
        "method": method,
        "request_count": request_counts[ip],
        "suspicious": suspicious,
        "severity": severity
    }

    if os.path.exists(LOG_FILE):
        try:
            with open(LOG_FILE, "r") as file:
                logs = json.load(file)
        except (json.JSONDecodeError, OSError):
            logs = []
    else:
        logs = []

    logs.append(entry)

    with open(LOG_FILE, "w") as file:
        json.dump(logs, file, indent=4)

    print("ACTIVITY DETECTED:", entry)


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

    def log_message(self, format, *args):
        # Keep default server messages out of the terminal
        pass


server = HTTPServer(("127.0.0.1", 8080), HoneypotHandler)

print("================================")
print(" PYTHON HTTP HONEYPOT STARTED")
print(" http://127.0.0.1:8080")
print("================================")

try:
    server.serve_forever()
except KeyboardInterrupt:
    print("\nHoneypot stopped.")
    server.server_close()
