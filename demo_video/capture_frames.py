"""Receive browser screenshots for the interaction demo."""

from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "capture"
SCENES = {"overview", "reports", "dispatch", "electrical", "keyword", "limits"}


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        scene = self.path.strip("/")
        if scene not in SCENES:
            self.send_error(404)
            return
        data = self.rfile.read(int(self.headers.get("Content-Length", "0")))
        if not data.startswith(b"\xff\xd8\xff"):
            self.send_error(415)
            return
        folder = ROOT / scene
        folder.mkdir(parents=True, exist_ok=True)
        index = len(list(folder.glob("*.jpg")))
        target = folder / f"{index:04d}.jpg"
        target.write_bytes(data)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(target.name.encode())


HTTPServer(("127.0.0.1", 5002), Handler).serve_forever()
