"""Ping-pong application - MOOC.fi DevOps with Kubernetes, Chapter 3 (ex. 2.1).

GET /pingpong answers "pong N" and increases the counter (in memory only:
the shared volume from ex. 1.11 was removed in 2.1, persistence returns
in ex. 2.7 with a Postgres database).
GET /pongs answers the current counter value without incrementing it, so
the Log output app can fetch it over HTTP instead of reading a shared file.
Written from scratch for this course; Python standard library only.
"""
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "3001"))

counter = 0
lock = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        global counter
        if self.path == "/pongs":
            with lock:
                body = str(counter).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path in ("/pingpong", "/"):
            with lock:
                counter += 1
                body = f"pong {counter}".encode()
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
    print(f"Ping-pong server started in port {PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
