#!/usr/bin/env python3
"""Lightweight dashboard server (standard library only).

Serves dashboard/index.html and three JSON endpoints:
- /api/status  — agent version, last scan time, alert count
- /api/latest  — the last scan summary (written by `python cli.py scan`)
- /api/alerts  — the alert history (written by every scan)

Run: python cli.py serve   (http://127.0.0.1:8000)
"""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from agent import __version__
from agent.store import load_alerts, load_latest, load_state

ROOT = Path(__file__).resolve().parent
DASHBOARD_DIR = ROOT / "dashboard"


class Handler(BaseHTTPRequestHandler):
    def _json(self, payload, status=200):
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _file(self, path, content_type):
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):  # noqa: N802 - stdlib naming
        if self.path in ("/", "/index.html"):
            self._file(DASHBOARD_DIR / "index.html", "text/html; charset=utf-8")
        elif self.path == "/api/status":
            state = load_state()
            self._json({
                "agent": "solana-long-tail-agent",
                "version": __version__,
                "status": "ok",
                "tracked_tokens": len(state.get("volume_baselines", {})),
            })
        elif self.path == "/api/latest":
            latest = load_latest()
            if latest is None:
                self._json({"note": "No scan yet — run `python cli.py scan` first."})
            else:
                self._json(latest)
        elif self.path == "/api/alerts":
            alerts = load_alerts()
            self._json({"alerts": alerts, "count": len(alerts)})
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, *args):  # keep the console clean
        pass


def main(port=8000):
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"dashboard at http://127.0.0.1:{port} (Ctrl-C to stop)")
    server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
