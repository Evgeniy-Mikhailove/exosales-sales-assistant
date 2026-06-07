from __future__ import annotations

import json
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from generator import ROOT, build_package, load_demo_input


HOST = "127.0.0.1"
PORT = 8097


class ExoSalesHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        if path in ("/", "/landing", "/landing/"):
            self.serve_file(ROOT / "landing" / "index.html")
        elif path == "/demo":
            self.serve_file(ROOT / "templates" / "demo.html")
        elif path == "/api/demo":
            self.send_json(load_demo_input().__dict__)
        elif path.startswith("/static/"):
            self.serve_file(ROOT / path.lstrip("/"))
        elif path.startswith("/landing/"):
            self.serve_file(ROOT / path.lstrip("/"))
        elif path.startswith("/output/"):
            self.serve_file(ROOT / path.lstrip("/"), as_attachment=True)
        else:
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path != "/api/generate":
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")
            return
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8")
        content_type = self.headers.get("Content-Type", "")
        if "application/json" in content_type:
            payload = json.loads(raw or "{}")
        else:
            payload = {k: v[0] for k, v in parse_qs(raw).items()}
        package = build_package(payload)
        self.send_json(package.__dict__)

    def serve_file(self, path: Path, as_attachment: bool = False) -> None:
        path = path.resolve()
        if ROOT not in path.parents and path != ROOT:
            self.send_error(HTTPStatus.FORBIDDEN, "Forbidden")
            return
        if not path.exists() or not path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "Not found")
            return
        ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        data = path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        if as_attachment:
            self.send_header("Content-Disposition", f'attachment; filename="{path.name}"')
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, payload: dict) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt: str, *args) -> None:
        print(f"[ExoSales] {self.address_string()} {fmt % args}")


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), ExoSalesHandler)
    print(f"ExoSales: http://{HOST}:{PORT}")
    print("Landing: /")
    print("Demo:    /demo")
    server.serve_forever()


if __name__ == "__main__":
    main()
