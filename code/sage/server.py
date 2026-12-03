"""Local HTTP API and dashboard. No coding model inference."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import socket

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")

import joblib

from router import load_encoder, route

SAGE_DIR = Path(__file__).resolve().parent
OUT = SAGE_DIR / "outputs"
FRONTEND = SAGE_DIR / "frontend"
EXPERIMENTS = SAGE_DIR / "experiments"
MODEL = OUT / "router.joblib"
FILES = {
    "/": (FRONTEND / "index.html", "text/html; charset=utf-8"),
    "/playground": (FRONTEND / "playground.html", "text/html; charset=utf-8"),
    "/playground.js": (FRONTEND / "playground.js", "text/javascript; charset=utf-8"),
    "/charts-ui.js": (FRONTEND / "charts-ui.js", "text/javascript; charset=utf-8"),
    "/api/research": (OUT / "research.json", "application/json"),
    "/api/audit": (EXPERIMENTS / "audit/audit_results.json", "application/json"),
    "/api/statement": (EXPERIMENTS / "statement/outputs/results.json", "application/json"),
    "/api/split": (OUT / "split.json", "application/json"),
    "/dashboard.js": (FRONTEND / "dashboard.js", "text/javascript; charset=utf-8"),
    "/dashboard.css": (FRONTEND / "dashboard.css", "text/css; charset=utf-8"),
    "/api/results": (OUT / "results.json", "application/json"),
    "/api/validation": (OUT / "validation.json", "application/json"),
    "/comparison.csv": (OUT / "comparison.csv", "text/csv; charset=utf-8"),
    "/tradeoff.png": (OUT / "tradeoff.png", "image/png"),
    "/resources.png": (OUT / "resources.png", "image/png"),
}


class SageServer(ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"
    allow_reuse_port = False

    def server_bind(self):
        # On Windows, SO_REUSEADDR can let two HTTP servers accept on the same port.
        if os.name == "nt":
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, body, mime):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def json_response(self, status, body):
        self.respond(status, json.dumps(body, allow_nan=False).encode(), "application/json")

    def do_GET(self):
        entry = FILES.get(self.path)
        if entry is None:
            self.json_response(404, {"error": "Page not found."})
            return
        path, mime = entry
        try:
            body = path.read_bytes()
        except FileNotFoundError:
            self.log_error("Missing file for %s: %s", self.path, path)
            self.json_response(404, {"error": f"Required SAGE file is missing: {path.relative_to(SAGE_DIR).as_posix()}"})
            return
        self.respond(200, body, mime)

    def do_POST(self):
        if self.headers.get("Host") not in self.server.allowed_hosts:
            self.json_response(403, {"error": "Use the local SAGE URL."})
            return
        if self.path not in {"/api/route", "/api/paraphrases"}:
            self.json_response(404, {"error": "Endpoint not found."})
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 1_000_000 or self.headers.get_content_type() != "application/json":
                raise ValueError("Send a JSON request no larger than 1 MB.")
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise ValueError("Send a JSON object.")
            single = self.path == "/api/route"
            prompts = [data.get("prompt")] if single else data.get("prompts")
            if not isinstance(prompts, list) or not (1 if single else 2) <= len(prompts) <= 12:
                raise ValueError("Enter between 2 and 12 prompts.")
            if any(not isinstance(p, str) or not p.strip() or len(p) > 30000 for p in prompts):
                raise ValueError("Each prompt needs 1 to 30,000 characters.")
        except (ValueError, UnicodeError) as error:
            self.json_response(400, {"error": str(error)})
            return
        bundle, encoder = self.server.router
        results = [route(bundle, p.strip(), encoder) for p in prompts]
        if single:
            self.json_response(200, results[0])
        else:
            self.json_response(200, {
                "routes": results, "unanimous": len({r["selected"] for r in results}) == 1,
            })


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    required = [MODEL, *(path for path, _ in FILES.values())]
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        parser.exit(1, "Required SAGE files are missing. Restore them from the checkout:\n  " +
                    "\n  ".join(missing) + "\n")
    try:
        server = SageServer(("127.0.0.1", args.port), Handler)
    except OSError as error:
        parser.exit(1, f"Could not listen on 127.0.0.1:{args.port}: {error}. "
                    "Stop any earlier SAGE server on that port or choose another port with --port.\n")
    with server:
        bundle = joblib.load(MODEL)
        encoder = load_encoder() if bundle["encoder"] else None
        route(bundle, "Return the sum of two numbers.", encoder)
        port = server.server_port
        server.allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        server.router = bundle, encoder
        print(f"SAGE dashboard at http://127.0.0.1:{port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()

