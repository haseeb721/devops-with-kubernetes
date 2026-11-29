"""Log output application - MOOC.fi DevOps with Kubernetes, Chapter 5.

Modes (env MODE):
  log    - print "<timestamp>: <hash>" every 5 seconds (exercises 1.1-1.9)
  writer - write a fresh timestamp to LOG_FILE every 5 seconds (ex. 1.10)
  reader - read the timestamp from LOG_FILE and print it with the hash (ex. 1.10)

When PORT > 0 an HTTP server answers GET / and /status with the current
timestamp and hash, plus "Ping / Pongs: N" (ex. 1.7). Since ex. 2.1 the
pong count is fetched over HTTP from the Ping-pong app (PINGPONG_URL)
instead of being read from a shared volume file.
GET /healthz answers 200 "ok" for the readiness probe (ex. 4.1).
Written from scratch for this course; Python standard library only.
"""
import os
import threading
import time
import urllib.request
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HASH = str(uuid.uuid4())
MODE = os.environ.get("MODE", "log")
LOG_FILE = os.environ.get("LOG_FILE", "/usr/src/app/files/timestamp.txt")
PINGPONG_URL = os.environ.get("PINGPONG_URL", "")
GREETER_URL = os.environ.get("GREETER_URL", "")
MESSAGE = os.environ.get("MESSAGE", "")
PORT = int(os.environ.get("PORT", "0"))


def now_iso():
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def read_greeting():
    # Exercise 5.3: fetch the greeter /status (through the ambient
    # waypoint, which splits 75/25 between greeter-v1 and greeter-v2).
    if not GREETER_URL:
        return None
    try:
        with urllib.request.urlopen(GREETER_URL, timeout=2) as r:
            return r.read().decode().strip()
    except Exception:  # noqa: BLE001 - greeter may be down, omit the line
        return None


def read_count():
    if not PINGPONG_URL:
        return None
    try:
        with urllib.request.urlopen(PINGPONG_URL, timeout=3) as r:
            return r.read().decode().strip()
    except Exception:  # noqa: BLE001 - ping-pong may be down, omit the line
        return None


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/healthz":
            body = b"ok\n"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path in ("/", "/status"):
            body = f"{now_iso()}: {HASH}\n"
            n = read_count()
            if n is not None:
                body += f"Ping / Pongs: {n}\n"
            if self.path == "/status" and MESSAGE:
                body += f"Message: {MESSAGE}\n"
            if self.path == "/status":
                g = read_greeting()
                if g is not None:
                    body += f"Greetings: {g}\n"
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
