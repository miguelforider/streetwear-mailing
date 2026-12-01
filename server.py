#!/usr/bin/env python3
"""
Streetwear & Moto Swipe File - Local Web Server
Sirve el visor unificado (index.html) en http://localhost:8000 y expone /api/sync
para descargar nuevas newsletters desde Mail.tm bajo demanda.
"""

import http.server
import json
import os
import socketserver
import subprocess
import sys
import urllib.parse
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ARCHIVE_DIR = BASE_DIR / "archive"
INDEX_FILE = ARCHIVE_DIR / "index.json"
PORT = 8000


class SwipeFileHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        path = urllib.parse.urlparse(self.path).path
        if path in ("/", "/index.html", "/archive/index.json"):
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
        super().end_headers()

    def _send_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)

        if parsed.path == "/api/status":
            self._send_json({"local": True})
            return

        if parsed.path == "/api/emails":
            if INDEX_FILE.exists():
                data = json.loads(INDEX_FILE.read_text(encoding="utf-8"))
                self._send_json(data)
            else:
                self._send_json([])
            return

        super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/sync":
            fetcher_script = BASE_DIR / "fetch_newsletters.py"
            try:
                res = subprocess.run(
                    [sys.executable, str(fetcher_script)],
                    capture_output=True,
                    text=True,
                    timeout=120,
                )
                self._send_json({
                    "success": res.returncode == 0,
                    "output": res.stdout,
                    "error": res.stderr,
                })
            except Exception as e:
                self._send_json({"success": False, "error": str(e)}, status=500)
            return

        self.send_response(404)
        self.end_headers()


def main():
    os.chdir(BASE_DIR)
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer(("", PORT), SwipeFileHandler) as httpd:
        print(f"[✓] Servidor Swipe File disponible en: http://localhost:{PORT}")
        print("    Presiona Ctrl+C para detener.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServidor detenido.")


if __name__ == "__main__":
    main()
