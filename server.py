#!/usr/bin/env python3
"""
Minimal HTTP server for PoC deployment.
Serves index.html and target.html, logs all requests to logs/requests.log.
Run: python3 server.py
Port: 8080 (exposed via Codespace port forwarding)
"""

import http.server
import socketserver
import os
import datetime
import json

LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "requests.log")
PORT = 8080

os.makedirs(LOG_DIR, exist_ok=True)


class LoggingRequestHandler(http.server.SimpleHTTPRequestHandler):
    def log_request_details(self, method, path):
        timestamp = datetime.datetime.now().isoformat()
        client = self.client_address[0]
        user_agent = self.headers.get("User-Agent", "unknown")
        referrer = self.headers.get("Referer", "-")

        entry = {
            "timestamp": timestamp,
            "method": method,
            "path": path,
            "client": client,
            "user_agent": user_agent,
            "referrer": referrer,
        }
        line = json.dumps(entry) + "\n"

        with open(LOG_FILE, "a") as f:
            f.write(line)
        print(f"[{timestamp}] {method} {path} | UA: {user_agent[:80]}")

    def do_GET(self):
        self.log_request_details("GET", self.path)
        super().do_GET()


def main():
    # Serve from the repo root so /index.html and /target.html resolve
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    with socketserver.TCPServer(("", PORT), LoggingRequestHandler) as httpd:
        print(f"PoC server running on port {PORT}")
        print(f"  Attacker page: http://localhost:{PORT}/index.html")
        print(f"  Target page:   http://localhost:{PORT}/target.html")
        print(f"  Log file:      {os.path.abspath(LOG_FILE)}")
        httpd.serve_forever()


if __name__ == "__main__":
    main()   
