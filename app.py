"""Serve the workbench and stream full simulations on demand."""
import argparse
import json
import os
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from batch import record, sample
from engine import DEFAULT_MODEL, MODEL_VERSION, PAIRS, RADIUS_RANGE, SHELL_RANGE

ROOT = Path(__file__).resolve().parent
FILES = {
    "/": ("app/index.html", "text/html; charset=utf-8"),
    "/ui.js": ("app/ui.js", "text/javascript; charset=utf-8"),
    "/styles.css": ("app/styles.css", "text/css; charset=utf-8"),
    "/validation.json": ("results/validation.json", "application/json"),
    "/validation.svg": ("results/comparison.svg", "image/svg+xml"),
}
SLOTS = threading.BoundedSemaphore(2)


def encode(value):
    return json.dumps(value, allow_nan=False, separators=(",", ":")).encode()


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, content, payload):
        self.send_response(status)
        self.send_header("Content-Type", content)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(payload)

    def send_json(self, status, value):
        self.respond(status, "application/json", encode(value))

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/api/settings":
            self.send_json(200, {"pairs": list(PAIRS), "default": DEFAULT_MODEL,
                                 "version": MODEL_VERSION, "radius": RADIUS_RANGE, "shell": SHELL_RANGE})
        elif path == "/health":
            self.send_json(200, {"status": "ok"})
        elif path in FILES and (ROOT / FILES[path][0]).is_file():
            filename, mime = FILES[path]
            self.respond(200, mime, (ROOT / filename).read_bytes())
        else:
            self.send_error(404)

    def do_POST(self):
        path = urlsplit(self.path).path
        if path not in ("/api/single", "/api/batch"):
            self.send_error(404)
            return
        if not SLOTS.acquire(blocking=False):
            self.send_json(503, {"error": "Two simulations are already running. Retry shortly."})
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= 16384 or self.headers.get_content_type() != "application/json":
                raise ValueError("Send a JSON configuration of 1 to 16,384 bytes.")
            spec = json.loads(self.rfile.read(length))
            model = spec.get("model", DEFAULT_MODEL)
            if path == "/api/single":
                self.send_json(200, record(spec["geometry"], model=model))
                return
            mode, seed = spec["mode"], spec["seed"]
            geometry = sample(spec["count"], spec["pairs"], spec["radius"], spec["shell"], mode, seed)
            self.stream(geometry, model, mode, seed)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except (ValueError, TypeError, KeyError, AttributeError, ArithmeticError) as exc:
            self.send_json(400, {"error": str(exc)})
        finally:
            SLOTS.release()

    def stream(self, geometry, model, mode, seed):
        first = record(geometry[0], model=model, mode=mode, seed=seed)
        self.send_response(200)
        self.send_header("Content-Type", "application/x-ndjson")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Accel-Buffering", "no")
        self.end_headers()

        def send(value):
            self.wfile.write(encode(value) + b"\n")
            self.wfile.flush()

        send({"record": first})
        try:
            for config in geometry[1:]:
                send({"record": record(config, model=model, mode=mode, seed=seed)})
        except (ValueError, ArithmeticError) as exc:
            send({"error": str(exc)})
            return
        send({"complete": True})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=int(os.getenv("PORT", 8765)))
    parser.add_argument("--open", action="store_true", help="Open the workbench in your default browser.")
    args = parser.parse_args()
    with ThreadingHTTPServer((args.host, args.port), Handler) as server:
        print(f"Physics-Based Simulation of Core–Shell Quantum Dots · http://{args.host}:{server.server_port}", flush=True)
        if args.open:
            webbrowser.open(f"http://127.0.0.1:{server.server_port}")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
