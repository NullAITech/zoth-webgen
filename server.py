#!/usr/bin/env python3
"""
Zoth WebGen — Lightweight HTTP Server & API Daemon
Provides zero-egress local UI serving and compilation endpoints on port 8092.
"""

import os
import sys
import json
import argparse
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT_DIR = Path(__file__).resolve().parent

def _preview_html(root: Path, relative: str = "page.html") -> str:
    """Inline CSS and JS so the studio iframe can render without the project's files."""
    page = (root / "audit" / relative).read_text(encoding="utf-8")
    css = (root / "public" / "css" / "site.css").read_text(encoding="utf-8")
    page = page.replace(
        '<link rel="stylesheet" href="/css/site.css">',
        "<style>\n" + css + "\n</style>",
        1,
    )
    for name in ("site.js", "webgpu.js", "webmcp.js"):
        source = (root / "public" / "js" / name).read_text(encoding="utf-8")
        page = page.replace(
            f'<script src="/js/{name}" defer></script>',
            "<script>\n" + source + "\n</script>",
            1,
        )
    return page.replace('  <script type="module" src="/src/main.jsx"></script>\n', "")

class WebGenHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT_DIR), **kwargs)

    def do_GET(self):
        if self.path in ('/api/health', '/health'):
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({
                "status": "healthy",
                "service": "zoth-webgen",
                "version": "3.0.0",
                "zero_egress": True,
                "stacks": ["html", "astro", "react", "react-mui"]
            }).encode('utf-8'))
            return
        elif self.path == '/api/stacks':
            from foundry import STACKS, THEMES
            from webgen_engine import TEMPLATES
            self._json({
                "stacks": list(STACKS),
                "themes": list(THEMES),
                "templates": list(TEMPLATES),
            })
            return
        elif self.path.startswith('/api/presets'):
            from urllib.parse import parse_qs, urlparse
            from foundry.brief import search_presets
            query = parse_qs(urlparse(self.path).query)
            self._json(search_presets(
                (query.get("q") or [""])[0],
                (query.get("category") or [""])[0],
                limit=int((query.get("limit") or ["20"])[0] or 20),
            ))
            return
        elif self.path == '/api/templates':
            from webgen_engine import TEMPLATES
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            summary = {k: {"title": v["title"], "category": v.get("category", "SOVEREIGN"), "description": v["description"]} for k, v in TEMPLATES.items()}
            self.wfile.write(json.dumps(summary).encode('utf-8'))
            return
        return super().do_GET()

    def do_POST(self):
        if self.path != '/api/compile':
            self.send_error(404)
            return
        length = int(self.headers.get('Content-Length') or 0)
        if length > 65536:
            self.send_error(413)
            return
        raw = self.rfile.read(length) if length else b'{}'
        try:
            payload = json.loads(raw.decode('utf-8'))
            from foundry import SiteSpec, audit_project, compile_project
            import tempfile
            spec = SiteSpec.from_mapping(payload)
            with tempfile.TemporaryDirectory() as tmp:
                compiled = compile_project(spec, tmp)
                report = audit_project(tmp)
                root = Path(tmp)
                pages = {
                    "home": _preview_html(root, "page.html"),
                    "work": _preview_html(root, "work.html"),
                    "about": _preview_html(root, "about.html"),
                    "contact": _preview_html(root, "contact.html"),
                }
            self._json({
                "html": pages["home"],
                "pages": pages,
                "stack": compiled["stack"],
                "canonical": compiled["canonical"],
                "family": compiled.get("family") or "",
                "name": compiled.get("name") or "",
                "preset": compiled.get("preset") or "",
                "colors": compiled.get("colors") or {},
                "audit": {
                    "score": report["score"],
                    "healthy": report["healthy"],
                    "passed": report["passed"],
                    "total": report["total"],
                },
            })
        except Exception as exc:
            self._json({"error": str(exc)}, status=400)

    def _json(self, payload, status=200):
        body = json.dumps(payload).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        # Quiet logging
        pass

def run_server(host: str = "127.0.0.1", port: int = 8092) -> None:
    server = ThreadingHTTPServer((host, port), WebGenHandler)
    print(f"⚡ Zoth WebGen Server listening on http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
        server.server_close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Zoth WebGen HTTP Server")
    parser.add_argument("--host", default="127.0.0.1", help="Host interface")
    parser.add_argument("--port", type=int, default=8092, help="Port to listen on (default: 8092)")
    args = parser.parse_args()
    run_server(args.host, args.port)
