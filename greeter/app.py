"""Greeter microservice - MOOC DevOps with Kubernetes, ex. 5.3.

Serves GET / and /status with the greeting from the GREETING env var
and the version from VERSION, and GET /healthz with "ok".
Two versions (v1/v2) are deployed; an Istio ambient waypoint +
HTTPRoute splits traffic 75/25 between them.
Python standard library only.
"""
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

GREETING = os.environ.get("GREETING", "Hello from greeter")
VERSION = os.environ.get("VERSION", "v1")
PORT = int(os.environ.get("PORT", "3000"))


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", "/status"):
            body = f"{GREETING} ({VERSION})\n".encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/healthz":
            body = b"ok\n"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
