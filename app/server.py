#!/usr/bin/env python3
"""Lightweight observability-ready Python microservice for CI/CD & Kubernetes labs."""

from __future__ import annotations

import json
import os
import signal
import socket
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
LISTEN_HOST = os.getenv("LISTEN_HOST", "0.0.0.0")
LISTEN_PORT = int(os.getenv("LISTEN_PORT", "8080"))
START_TIME = time.monotonic()

_req_lock = threading.Lock()
_req_counts: dict[str, int] = {}


def record_request(path: str) -> int:
    with _req_lock:
        _req_counts[path] = _req_counts.get(path, 0) + 1
        return sum(_req_counts.values())


def get_status_payload() -> dict:
    return {
        "service": "ci-cd-docker-k8s-lab",
        "version": APP_VERSION,
        "hostname": socket.gethostname(),
        "uptime_seconds": round(time.monotonic() - START_TIME, 2),
        "total_requests": sum(_req_counts.values()),
    }


def render_prometheus_metrics() -> str:
    uptime = time.monotonic() - START_TIME
    lines = [
        "# HELP app_uptime_seconds Service uptime in seconds.",
        "# TYPE app_uptime_seconds gauge",
        f"app_uptime_seconds {uptime:.2f}",
        "# HELP app_requests_total Total HTTP requests handled.",
        "# TYPE app_requests_total counter",
    ]
    with _req_lock:
        for path, count in sorted(_req_counts.items()):
            lines.append(f'app_requests_total{{path="{path}"}} {count}')
    return "\n".join(lines) + "\n"


class AppHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt: str, *args) -> None:
        return

    def _send(self, code: int, body: bytes, content_type: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        record_request(self.path)
        if self.path == "/healthz":
            self._send(200, b'{"status":"alive"}', "application/json")
        elif self.path == "/readyz":
            self._send(200, b'{"status":"ready"}', "application/json")
        elif self.path == "/api/status":
            self._send(200, json.dumps(get_status_payload()).encode("utf-8"), "application/json")
        elif self.path == "/metrics":
            self._send(200, render_prometheus_metrics().encode("utf-8"), "text/plain; version=0.0.4")
        else:
            self._send(404, b'{"error":"not found"}', "application/json")


def create_server(host: str = LISTEN_HOST, port: int = LISTEN_PORT) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), AppHandler)


def main() -> int:
    server = create_server()
    print(f"Listening on {LISTEN_HOST}:{LISTEN_PORT} (v{APP_VERSION})", flush=True)
    signal.signal(signal.SIGTERM, lambda *_: threading.Thread(target=server.shutdown).start())
    signal.signal(signal.SIGINT, lambda *_: threading.Thread(target=server.shutdown).start())
    server.serve_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
