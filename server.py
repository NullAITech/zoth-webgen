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

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.end_headers()

    def do_GET(self):
        if self.path in ('/api/health', '/health', '/api/status', '/status'):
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
        elif self.path == '/api/production-templates':
            from foundry.oneshot import list_production_templates, UNCOMMON_SHADERS
            self._json({
                "count": len(list_production_templates()),
                "shaders": list(UNCOMMON_SHADERS),
                "templates": list_production_templates(),
            })
            return
        elif self.path.startswith('/api/download-zip'):
            import io, zipfile
            from urllib.parse import parse_qs, urlparse
            query = parse_qs(urlparse(self.path).query)
            dir_param = (query.get("dir") or [""])[0].strip()
            target_dir = Path(dir_param).resolve() if dir_param else None
            allowed_root = Path("/home/zoth/NullAITech/generated-sites").resolve()
            if not target_dir or not target_dir.is_dir() or not str(target_dir).startswith(str(allowed_root)):
                self._json({"error": "Valid generated project directory required"}, status=400)
                return
            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
                for fp in sorted(target_dir.rglob("*")):
                    if fp.is_file():
                        zf.write(fp, str(fp.relative_to(target_dir)))
            zip_bytes = buf.getvalue()
            slug_name = target_dir.name or "webgen-bundle"
            self.send_response(200)
            self.send_header('Content-Type', 'application/zip')
            self.send_header('Content-Disposition', f'attachment; filename="{slug_name}.zip"')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Content-Length', str(len(zip_bytes)))
            self.end_headers()
            self.wfile.write(zip_bytes)
            return
        return super().do_GET()

    def do_POST(self):
        if self.path not in ('/api/compile', '/api/oneshot', '/api/deploy'):
            self.send_error(404)
            return
        length = int(self.headers.get('Content-Length') or 0)
        if length > 262144:
            self.send_error(413)
            return
        raw = self.rfile.read(length) if length else b'{}'
        try:
            payload = json.loads(raw.decode('utf-8'))
            if self.path == '/api/oneshot':
                from foundry.oneshot import synthesize_oneshot
                self._json(synthesize_oneshot(payload))
                return
            if self.path == '/api/deploy':
                from foundry.oneshot import deploy_to_netlify, synthesize_oneshot
                out_dir = str(payload.get("output_dir") or "").strip()
                if out_dir and Path(out_dir).is_dir():
                    dep = deploy_to_netlify(out_dir, site_name=str(payload.get("site_name") or payload.get("name") or ""))
                    self._json({"ok": True, "deployment": dep, "output_dir": out_dir})
                else:
                    payload["deploy"] = True
                    self._json(synthesize_oneshot(payload))
                return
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

class ReusableThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True


def run_server(host: str = "127.0.0.1", port: int = 8092) -> None:
    import urllib.request
    try:
        with urllib.request.urlopen(f"http://{host}:{port}/api/health", timeout=1.5) as resp:
            info = json.loads(resp.read().decode("utf-8"))
            if info.get("service") == "zoth-webgen":
                print(f"⚡ Zoth WebGen Server is already active on http://{host}:{port}")
                return
    except Exception:
        pass

    actual_port = port
    server = None
    for candidate in [port, 8788, 8789, 8791]:
        try:
            server = ReusableThreadingHTTPServer((host, candidate), WebGenHandler)
            actual_port = candidate
            break
        except OSError:
            continue
    if server is None:
        server = ReusableThreadingHTTPServer((host, 0), WebGenHandler)
        actual_port = server.server_port

    print(f"⚡ Zoth WebGen Server listening on http://{host}:{actual_port}")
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
