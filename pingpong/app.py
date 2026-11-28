"""Ping-pong application - MOOC.fi DevOps with Kubernetes, Chapter 2 (ex. 1.9).

GET /pingpong answers "pong N" and increases the counter (in memory).
When COUNT_FILE is set the counter is also saved to that file (ex. 1.11)
and resumed from it on startup so the count survives a pod restart.
Written from scratch for this course; Python standard library only.
"""
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "3001"))
COUNT_FILE = os.environ.get("COUNT_FILE", "/usr/src/app/data/pingpongs.txt")

counter = 0
try:
    with open(COUNT_FILE) as f:
        counter = int(f.read().strip())
except (OSError, ValueError):
    counter = 0


def save_count():
    try:
        os.makedirs(os.path.dirname(COUNT_FILE), exist_ok=True)
        with open(COUNT_FILE, "w") as f:
            f.write(str(counter))
    except OSError:
        pass


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        global counter
        if self.path in ("/pingpong", "/"):
            counter += 1
            save_count()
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
