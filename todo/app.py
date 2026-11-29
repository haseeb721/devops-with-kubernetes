"""Todo application (the course project) - MOOC.fi DevOps with Kubernetes, Ch. 5.

- Prints "Server started in port NNNN" on startup (ex. 1.2, PORT env var)
- GET / returns a simple HTML page (ex. 1.5)
- Hourly image from picsum.photos, cached in a volume (ex. 1.12, SHOW_IMAGE=true)
- Input field (max 140 chars), send button, todo list (ex. 1.13).
  Since ex. 2.2 the todo items live in the separate todo-backend service
  (TODO_BACKEND_URL): GET / fetches them from there and POST /todos is
  forwarded to it; the app itself only serves the page and the picture.
- Ex. 4.5: done todos render struck through; each open todo has a "Done"
  button that POSTs /todos/<id>/done (forwarded to the backend).
- GET /healthz answers 200 "ok" for the readiness probe (ex. 4.1).
Written from scratch for this course; Python standard library only.
"""
import html
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "3000"))
IMAGE_FILE = os.environ.get("IMAGE_FILE", "/usr/src/app/files/image.jpg")
IMAGE_URL = "https://picsum.photos/1200"
CACHE_SECONDS = 3600
SHOW_IMAGE = os.environ.get("SHOW_IMAGE", "false").lower() == "true"
TODO_BACKEND_URL = os.environ.get("TODO_BACKEND_URL", "http://todo-backend-svc:2345")

DONE_PATH = re.compile(r"^/todos/(\d+)/done$")


def ensure_image():
    """Download a random image unless a fresh cached copy exists."""
    try:
        if os.path.exists(IMAGE_FILE) and (
            time.time() - os.path.getmtime(IMAGE_FILE) < CACHE_SECONDS
        ):
            print("Using cached image", flush=True)
            return True
    except OSError:
        pass
    try:
        print("Downloading new image from picsum.photos", flush=True)
        req = urllib.request.Request(IMAGE_URL, headers={"User-Agent": "todo-app/1.0"})
        with urllib.request.urlopen(req, timeout=15) as r:
            data = r.read()
        os.makedirs(os.path.dirname(IMAGE_FILE), exist_ok=True)
        with open(IMAGE_FILE, "wb") as f:
            f.write(data)
        print(f"Image cached ({len(data)} bytes)", flush=True)
        return True
    except Exception as e:  # noqa: BLE001 - offline is fine, page still works
        print(f"Image download failed: {e}", flush=True)
        return False


def fetch_todos():
    """Return (list of todo dicts {id, content, done}, error or None)."""
    try:
        with urllib.request.urlopen(f"{TODO_BACKEND_URL}/todos", timeout=5) as r:
            items = json.loads(r.read().decode())
        return items, None
    except Exception as e:  # noqa: BLE001 - backend down: show the page anyway
        return [], str(e)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/healthz":
            body = b"ok\n"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/image.jpg":
            if os.path.exists(IMAGE_FILE):
                with open(IMAGE_FILE, "rb") as f:
                    data = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "image/jpeg")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
            else:
                self.send_response(404)
                self.end_headers()
            return
        if SHOW_IMAGE:
            ensure_image()
        todo_list, err = fetch_todos()
        rows = []
        for t in todo_list:
            text = html.escape(t["content"])
            if t.get("done"):
                rows.append(f"<li><s>{text}</s> (done)</li>")
            else:
                rows.append(
                    f'<li>{text} '
                    f'<form method="post" action="/todos/{t["id"]}/done" '
                    f'style="display:inline">'
                    f'<button type="submit">Done</button></form></li>'
                )
        items = "".join(rows)
        warning = (
            '<p><em>Todo backend unavailable, list could not be loaded.</em></p>'
            if err
            else ""
        )
        img = (
            '<p><img src="/image.jpg" width="600" alt="Hourly image"></p>'
            if SHOW_IMAGE and os.path.exists(IMAGE_FILE)
            else ""
        )
        page = f"""<!doctype html><html><head><meta charset="utf-8"><title>Todo App</title></head><body>
<h1>Todo App</h1>
<form method="post" action="/todos"><input name="todo" maxlength="140" placeholder="New todo (max 140 chars)"><button type="submit">Send</button></form>
<h2>Todos</h2>{warning}<ul>{items}</ul>{img}</body></html>"""
        data = page.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path == "/todos":
            length = int(self.headers.get("Content-Length", 0))
            raw = self.rfile.read(length)
            try:
                req = urllib.request.Request(
                    f"{TODO_BACKEND_URL}/todos",
                    data=raw,
                    headers={"Content-Type": "application/x-www-form-urlencoded"},
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=5):
                    pass
            except urllib.error.HTTPError as e:
                self.send_response(e.code)
                self.end_headers()
                self.wfile.write(e.read())
                return
            except Exception:  # noqa: BLE001 - backend unreachable
                self.send_response(503)
                self.end_headers()
                self.wfile.write(b"todo backend unavailable")
                return
            self.send_response(303)
            self.send_header("Location", "/")
            self.end_headers()
            return
        m = DONE_PATH.match(self.path)
        if m:
            # POST /todos/<id>/done (ex. 4.5): forward to the backend.
            length = int(self.headers.get("Content-Length", 0))
            if length:
                self.rfile.read(length)
            try:
                req = urllib.request.Request(
                    f"{TODO_BACKEND_URL}/todos/{m.group(1)}/done",
                    data=b"",
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=5):
                    pass
            except urllib.error.HTTPError as e:
                self.send_response(e.code)
                self.end_headers()
                self.wfile.write(e.read())
                return
            except Exception:  # noqa: BLE001 - backend unreachable
                self.send_response(503)
                self.end_headers()
                self.wfile.write(b"todo backend unavailable")
                return
            self.send_response(303)
            self.send_header("Location", "/")
            self.end_headers()
            return
        self.send_response(404)
        self.end_headers()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    if SHOW_IMAGE:
        ensure_image()
    print(f"Server started in port {PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
