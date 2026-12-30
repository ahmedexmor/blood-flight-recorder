#!/usr/bin/env python3
"""Local loopback playground server for blood-flight-recorder (port 8790).

Invokes the real compiled Blood v0.0.28 binary (`bin/blood-flight-recorder`) on
every API request. Strict 127.0.0.1/localhost Host guard, zero CORS, zero external deps.
"""
from __future__ import annotations

import json
import subprocess
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
BIN = ROOT / "bin" / "blood-flight-recorder"
HTML = Path(__file__).resolve().parent / "index.html"
ALLOWED_SCENARIOS = {"all", "double_charge", "retry_loop", "tenant_leak"}
ALLOWED_HOSTS = {"127.0.0.1:8790", "localhost:8790", "127.0.0.1", "localhost"}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return

    def _check_host(self) -> bool:
        host = (self.headers.get("Host") or "").strip().lower()
        if host not in ALLOWED_HOSTS:
            self.send_response(403)
            self.end_headers()
            self.wfile.write(b"forbidden host")
            return False
        return True

    def _send_json(self, code: int, payload: dict) -> None:
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:  # noqa: N802
        if not self._check_host():
            return
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html"):
            body = HTML.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/health":
            self._send_json(200, {"status": "ok", "binary_exists": BIN.exists()})
            return
        if parsed.path == "/api/run":
            qs = parse_qs(parsed.query)
            scenario = (qs.get("scenario", ["all"])[0] or "all").strip()
            guard = (qs.get("guard", ["on"])[0] or "on").strip()
            if scenario not in ALLOWED_SCENARIOS:
                self._send_json(400, {"error": "invalid scenario"})
                return
            guard_flag = "off" if guard == "off" else "on"
            if not BIN.exists():
                self._send_json(503, {"error": "compiled binary missing"})
                return
            t0 = time.perf_counter()
            proc = subprocess.run(
                [str(BIN), "--scenario", scenario, "--guard", guard_flag],
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            if proc.returncode != 0:
                self._send_json(500, {"error": (proc.stderr or proc.stdout).strip()[:300]})
                return
            data = json.loads(proc.stdout.strip())
            data["exec_ms"] = elapsed_ms
            data["binary_bytes"] = BIN.stat().st_size
            self._send_json(200, data)
            return
        self.send_response(404)
        self.end_headers()


def main() -> int:
    srv = ThreadingHTTPServer(("127.0.0.1", 8790), Handler)
    print("blood-flight-recorder playground live on http://127.0.0.1:8790", flush=True)
    srv.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
