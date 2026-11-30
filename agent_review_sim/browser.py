"""Serve the simulated HumanTempo example on loopback."""

import argparse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path

from .browser_model import FIXTURE, comparison_payload, edited_scenario, example_payload, scenario_inputs
from .scenario import load_scenario


STATIC = Path(__file__).with_name("browser_assets")
FILES = {"/": ("index.html", "text/html"), "/style.css": ("style.css", "text/css"),
         "/app.js": ("app.js", "text/javascript")}


class DemoServer(ThreadingHTTPServer):
    def __init__(self, port):
        self.base = load_scenario(FIXTURE)
        display = json.loads(FIXTURE.read_text(encoding="utf-8"))
        self.initial = example_payload(self.base, display.get("task_names", {}),
                                       title=display.get("title", "Scheduling example"))
        self.assets = {url: ((STATIC / file).read_bytes(), mime) for url, (file, mime) in FILES.items()}
        super().__init__(("127.0.0.1", port), Handler)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def respond(self, status, content, mime):
        self.send_response(status)
        self.send_header("Content-Type", f"{mime}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; style-src 'self' 'unsafe-inline'; "
                         "object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(content)

    def json_response(self, status, data):
        self.respond(status, json.dumps(data).encode("utf-8"), "application/json")

    def do_GET(self):
        if self.path == "/api/compare":
            self.json_response(HTTPStatus.OK, self.server.initial)
            return
        asset = self.server.assets.get(self.path)
        if asset is None:
            self.json_response(HTTPStatus.NOT_FOUND, {"error": "Page unavailable."})
            return
        self.respond(HTTPStatus.OK, *asset)

    def do_POST(self):
        if self.path != "/api/compare":
            self.json_response(HTTPStatus.NOT_FOUND, {"error": "Action unavailable."})
            return
        port = self.server.server_port
        allowed = (f"127.0.0.1:{port}", f"localhost:{port}")
        if (self.headers.get("Host") not in allowed
                or self.headers.get("Origin") not in (None, *(f"http://{host}" for host in allowed))):
            self.json_response(HTTPStatus.FORBIDDEN, {"error": "Open the example from its local address."})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 4096 or self.headers.get_content_type() != "application/json":
                raise ValueError
            body = json.loads(self.rfile.read(size))
        except (ValueError, RecursionError):
            self.json_response(HTTPStatus.BAD_REQUEST, {"error": "Send a small JSON object."})
            return
        try:
            scenario = edited_scenario(self.server.base, body)
        except ValueError as error:
            self.json_response(HTTPStatus.BAD_REQUEST, {"error": str(error)})
            return
        self.json_response(HTTPStatus.OK, {"inputs": scenario_inputs(scenario),
                                          "comparison": comparison_payload(scenario)})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    with DemoServer(args.port) as server:
        print(f"HumanTempo example at http://127.0.0.1:{server.server_port}/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
