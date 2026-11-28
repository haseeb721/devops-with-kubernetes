"""Log output application - MOOC.fi DevOps with Kubernetes, Chapter 2.

Modes (env MODE):
  log    - print "<timestamp>: <hash>" every 5 seconds (exercises 1.1-1.9)
  writer - write a fresh timestamp to LOG_FILE every 5 seconds (ex. 1.10)
  reader - read the timestamp from LOG_FILE and print it with the hash (ex. 1.10)

When PORT > 0 an HTTP server answers GET / and /status with the current
timestamp and hash, plus "Ping / Pongs: N" when COUNT_FILE exists (ex. 1.7, 1.11).
Written from scratch for this course; Python standard library only.
"""
import os
import threading
import time
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HASH = str(uuid.uuid4())
MODE = os.environ.get("MODE", "log")
LOG_FILE = os.environ.get("LOG_FILE", "/usr/src/app/files/timestamp.txt")
COUNT_FILE = os.environ.get("COUNT_FILE", "/usr/src/app/data/pingpongs.txt")
PORT = int(os.environ.get("PORT", "0"))


def now_iso():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def read_count():
    try:
        with open(COUNT_FILE) as f:
            return f.read().strip()
    except OSError:
        return None


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", "/status"):
            body = f"{now_iso()}: {HASH}\n"
            n = read_count()
            if n is not None:
                body += f"Ping / Pongs: {n}\n"
            data = body.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, *args):
        pass


def serve():
    if PORT > 0:
        ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()


def main():
    threading.Thread(target=serve, daemon=True).start()
    if MODE == "writer":
        while True:
            ts = now_iso()
            os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
            with open(LOG_FILE, "w") as f:
                f.write(ts)
            time.sleep(5)
    elif MODE == "reader":
        while True:
            try:
                with open(LOG_FILE) as f:
                    ts = f.read().strip()
            except OSError:
                ts = now_iso()
            print(f"{ts}: {HASH}", flush=True)
            time.sleep(5)
    else:
        while True:
            print(f"{now_iso()}: {HASH}", flush=True)
            time.sleep(5)


if __name__ == "__main__":
    main()
