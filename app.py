import json
import os
import socket
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


APP_NAME = os.getenv("APP_NAME", "k8s-starter")
MESSAGE = os.getenv("MESSAGE", "Hello from Kubernetes on AWS")
PORT = int(os.getenv("PORT", "8080"))


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/healthz":
            self.send_json({"status": "ok"})
            return

        if self.path in ("/", "/api"):
            self.send_json(
                {
                    "app": APP_NAME,
                    "message": MESSAGE,
                    "hostname": socket.gethostname(),
                    "version": "v2",
                }
            )
            return

        if self.path == "/time":
            now = datetime.now(timezone.utc)
            self.send_json(
                {
                    "timezone": "UTC",
                    "iso": now.isoformat(),
                    "unix": int(now.timestamp()),
                }
            )
            return

        self.send_json({"error": "not found"}, status=404)

    def send_json(self, body, status=200):
        payload = json.dumps(body, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, fmt, *args):
        print(f"{self.address_string()} - {fmt % args}")


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(f"{APP_NAME} listening on port {PORT}")
    server.serve_forever()
