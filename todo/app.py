"""Todo application (the course project) - MOOC.fi DevOps with Kubernetes, Ch. 2.

- Prints "Server started in port NNNN" on startup (ex. 1.2, PORT env var)
- GET / returns a simple HTML page (ex. 1.5)
- Hourly image from picsum.photos, cached in a volume (ex. 1.12, SHOW_IMAGE=true)
- Input field (max 140 chars), send button, hardcoded todo list (ex. 1.13)
Written from scratch for this course; Python standard library only.
"""
import os
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "3000"))
IMAGE_FILE = os.environ.get("IMAGE_FILE", "/usr/src/app/files/image.jpg")
IMAGE_URL = "https://picsum.photos/1200"
CACHE_SECONDS = 3600
SHOW_IMAGE = os.environ.get("SHOW_IMAGE", "false").lower() == "true"

TODOS = ["Learn Kubernetes", "Deploy the todo app", "Buy milk"]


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


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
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
        items = "".join(f"<li>{t}</li>" for t in TODOS)
        img = (
            '<p><img src="/image.jpg" width="600" alt="Hourly image"></p>'
            if SHOW_IMAGE and os.path.exists(IMAGE_FILE)
            else ""
        )
        html = f"""<!doctype html><html><head><meta charset="utf-8"><title>Todo App</title></head><body>
<h1>Todo App</h1>
<form method="post" action="/todos"><input name="todo" maxlength="140" placeholder="New todo (max 140 chars)"><button type="submit">Send</button></form>
<h2>Todos</h2><ul>{items}</ul>{img}</body></html>"""
        data = html.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        self.rfile.read(length)
        self.send_response(303)
        self.send_header("Location", "/")
        self.end_headers()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    if SHOW_IMAGE:
        ensure_image()
    print(f"Server started in port {PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
