"""Todo backend service - MOOC.fi DevOps with Kubernetes, Chapter 5 (ex. 4.6).

The todo application (the course project) is split in two: the todo app
serves the HTML page and the hourly picture, this service owns the todo
items. Since ex. 2.8 the todos live in a Postgres database (StatefulSet
todo-postgres-ss) instead of memory, so they survive pod restarts.
Connection settings come from the todo-postgres-config ConfigMap (host,
port, user, database) and the todo-postgres-secret Secret (password).

  GET  /todos            -> JSON list of {"id": int, "content": str, "done": bool}
  POST /todos            -> form field "todo" (or "content", or JSON {"todo": ...}),
                           creates a todo, answers 201 + the created todo as JSON.
  POST /todos/<id>/done  -> marks the todo done, answers 200 + the todo as JSON
                           (ex. 4.5; the "done" column already existed since 2.8).
  GET  /healthz          -> 200 "ok" when a SELECT 1 against the database succeeds
                           (readiness probe, ex. 4.1); reconnects once if the pooled
                           connection went stale, otherwise 503.
  Ex. 4.6: every create / mark-done also publishes one JSON event to the
  NATS subject "todos" (fire-and-forget, in a thread, so a down broker
  never blocks a todo). The broadcaster service subscribes and logs them.
  Pure stdlib: the NATS publish is a raw TCP socket (INFO -> CONNECT ->
  PUB -> PING). NATS_HOST/NATS_PORT env, defaults my-nats:4222.
Written from scratch for this course; psycopg2 is the only extra dependency.
"""
import json
import os
import socket
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import psycopg2

PORT = int(os.environ.get("PORT", "2345"))
MAX_TODO_LENGTH = 140
NATS_HOST = os.environ.get("NATS_HOST", "my-nats")
NATS_PORT = int(os.environ.get("NATS_PORT", "4222"))

DB = {
    "host": os.environ.get("PGHOST", "todo-postgres-svc"),
    "port": int(os.environ.get("PGPORT", "5432")),
    "user": os.environ.get("PGUSER", "postgres"),
    "password": os.environ.get("PGPASSWORD", "example"),
    "dbname": os.environ.get("PGDATABASE", "todos"),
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
        "CREATE TABLE IF NOT EXISTS todos"
        " (id SERIAL PRIMARY KEY, content TEXT NOT NULL,"
        "  done BOOLEAN NOT NULL DEFAULT FALSE,"
        "  created_at TIMESTAMPTZ NOT NULL DEFAULT now())"
    )
    cur.execute("SELECT COUNT(*) FROM todos")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO todos (content) VALUES (%s)",
            [("Learn Kubernetes",), ("Deploy the todo app",), ("Buy milk",)],
        )


def list_todos():
    with conn.cursor() as cur:
        cur.execute("SELECT id, content, done FROM todos ORDER BY id")
        return [
            {"id": row[0], "content": row[1], "done": row[2]}
            for row in cur.fetchall()
        ]


def add_todo(content):
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO todos (content) VALUES (%s) RETURNING id, content, done",
            (content,),
        )
        row = cur.fetchone()
        return {"id": row[0], "content": row[1], "done": row[2]}


def mark_done(todo_id):
    """Set done=true for one todo; return the todo dict or None."""
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE todos SET done = TRUE WHERE id = %s "
            "RETURNING id, content, done",
            (todo_id,),
        )
        row = cur.fetchone()
        if row is None:
            return None
        return {"id": row[0], "content": row[1], "done": row[2]}


def publish_nats(event, todo):
    """Publish one event to NATS subject "todos" (fire-and-forget).

    Opens a fresh TCP connection, reads the server INFO, sends CONNECT,
    then PUB. Any failure is logged and swallowed: NATS must never break
    a todo request.
    """
    payload = json.dumps({"event": event, **todo}).encode()
    try:
        with socket.create_connection((NATS_HOST, NATS_PORT), timeout=3) as s:
            f = s.makefile("rb")
            info = f.readline()
            if not info.startswith(b"INFO"):
                print(f"NATS publish: unexpected greeting {info!r}", flush=True)
                return
            connect_json = json.dumps(
                {
                    "verbose": False,
                    "pedantic": False,
                    "tls_required": False,
                    "name": "todo-backend",
                    "lang": "python",
                    "version": "1.0",
                    "protocol": 1,
                }
            ).encode()
            s.sendall(b"CONNECT " + connect_json + b"\r\n")
            s.sendall(
                b"PUB todos " + str(len(payload)).encode() + b"\r\n" + payload + b"\r\n"
            )
            s.sendall(b"PING\r\n")
            # Read until PONG (flush): the server may send an async INFO
            # first (e.g. after a subscription); skip it, do not close
            # before the PONG or the PUB may be lost.
            for _ in range(10):
                line = f.readline()
                if not line or line.strip() == b"PONG":
                    break
    except Exception as e:  # noqa: BLE001 - NATS down must not break todos
        print(f"NATS publish failed: {e}", flush=True)


def publish_async(event, todo):
    threading.Thread(target=publish_nats, args=(event, todo), daemon=True).start()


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
        elif self.path in ("/todos", "/"):
            with lock:
                body = json.dumps(list_todos()).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        parts = self.path.strip("/").split("/")
        if len(parts) == 3 and parts[0] == "todos" and parts[2] == "done":
            # POST /todos/<id>/done (ex. 4.5)
            try:
                todo_id = int(parts[1])
            except ValueError:
                self.send_response(400)
                self.end_headers()
                self.wfile.write(b"bad todo id")
                return
            length = int(self.headers.get("Content-Length", 0))
            if length:
                self.rfile.read(length)
            with lock:
                todo = mark_done(todo_id)
            if todo is None:
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b"todo not found")
                return
            publish_async("todo_done", todo)
            body = json.dumps(todo).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path != "/todos":
            self.send_response(404)
            self.end_headers()
            return
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length)
        content = None
        ctype = self.headers.get("Content-Type", "")
        if "application/json" in ctype:
            try:
                data = json.loads(raw.decode())
                content = data.get("todo") or data.get("content")
            except (ValueError, AttributeError):
                content = None
        else:
            fields = urllib.parse.parse_qs(raw.decode())
            values = fields.get("todo") or fields.get("content")
            content = values[0] if values else None
        if content is None:
            content = ""
        content = content.strip()
        if not content:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"empty todo")
            return
        if len(content) > MAX_TODO_LENGTH:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"todo longer than 140 characters")
            return
        with lock:
            todo = add_todo(content)
        publish_async("todo_created", todo)
        body = json.dumps(todo).encode()
        self.send_response(201)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print(f"Todo backend started in port {PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
