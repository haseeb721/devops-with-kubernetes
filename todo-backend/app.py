"""Todo backend service - MOOC.fi DevOps with Kubernetes, Chapter 3 (ex. 2.2).

The todo application (the course project) is split in two: the todo app
serves the HTML page and the hourly picture, this service owns the todo
items. Todos are kept in memory for now (a Postgres database comes in
ex. 2.8).

  GET  /todos  -> JSON list of {"id": int, "content": str}
  POST /todos  -> form field "todo" (or "content", or JSON {"todo": ...}),
                 creates a todo, answers 201 + the created todo as JSON.
Written from scratch for this course; Python standard library only.
"""
import json
import os
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "2345"))
MAX_TODO_LENGTH = 140

todos = [
    {"id": 1, "content": "Learn Kubernetes"},
    {"id": 2, "content": "Deploy the todo app"},
    {"id": 3, "content": "Buy milk"},
]
next_id = 4
lock = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/todos", "/"):
            with lock:
                body = json.dumps(todos).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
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
        global next_id
        with lock:
            todo = {"id": next_id, "content": content}
            next_id += 1
            todos.append(todo)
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
