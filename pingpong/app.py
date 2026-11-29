"""Ping-pong application - MOOC.fi DevOps with Kubernetes, Chapter 5 (ex. 4.4).

GET /pingpong answers "pong N" and increases the counter, GET /pongs
answers the current counter value without incrementing it (for the
Log output app). Since ex. 2.7 the counter lives in a Postgres database
(StatefulSet postgres-ss, ex. 2.7) instead of memory, so it survives pod
restarts. Connection settings come from the postgres-config ConfigMap
(host, port, user, database) and the postgres-secret Secret (password).
GET /healthz answers 200 "ok" when a SELECT 1 against the database
succeeds (readiness probe, ex. 4.1); it reconnects once if the pooled
connection went stale, otherwise 503.
Written from scratch for this course; psycopg2 is the only extra dependency.
"""
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import psycopg2

PORT = int(os.environ.get("PORT", "3001"))

DB = {
    "host": os.environ.get("PGHOST", "postgres-svc"),
    "port": int(os.environ.get("PGPORT", "5432")),
    "user": os.environ.get("PGUSER", "postgres"),
    "password": os.environ.get("PGPASSWORD", "example"),
    "dbname": os.environ.get("PGDATABASE", "postgres"),
}

lock = threading.Lock()


def connect():
    """Connect to Postgres, retrying until it is up (it may start later)."""
    for attempt in range(30):
        try:
            conn = psycopg2.connect(**DB)
            conn.autocommit = True
            return conn
        except Exception as e:  # noqa: BLE001 - retry on any connection error
            print(f"DB connect attempt {attempt + 1} failed: {e}", flush=True)
            time.sleep(2)
    raise RuntimeError("could not connect to Postgres after 30 attempts")


conn = connect()
with conn.cursor() as cur:
    cur.execute(
        "CREATE TABLE IF NOT EXISTS counter"
        " (id INTEGER PRIMARY KEY, value INTEGER NOT NULL DEFAULT 0)"
    )
    cur.execute("INSERT INTO counter (id, value) VALUES (1, 0) ON CONFLICT (id) DO NOTHING")


def read_count():
    with conn.cursor() as cur:
        cur.execute("SELECT value FROM counter WHERE id = 1")
        return cur.fetchone()[0]


def bump_count():
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE counter SET value = value + 1 WHERE id = 1 RETURNING value"
        )
        return cur.fetchone()[0]


def db_ok():
    """True when the database answers SELECT 1; reconnect once if stale."""
    global conn
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            return cur.fetchone()[0] == 1
    except Exception:  # noqa: BLE001 - connection may have gone stale
        try:
            conn = connect()
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                return cur.fetchone()[0] == 1
        except Exception:  # noqa: BLE001 - database genuinely down
            return False


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/healthz":
            with lock:
                ok = db_ok()
            body = b"ok\n" if ok else b"db unavailable\n"
            self.send_response(200 if ok else 503)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/pongs":
            with lock:
                body = str(read_count()).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path in ("/pingpong", "/"):
            with lock:
                body = f"pong {bump_count()}".encode()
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
    print(f"Ping-pong server started in port {PORT} (4.4 canary)", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
