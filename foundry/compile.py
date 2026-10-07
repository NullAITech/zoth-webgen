"""Write a stack project and the shared discovery files."""

from __future__ import annotations

import json
from pathlib import Path

from foundry.discovery import (
    ai_txt,
    astro_config,
    ax_manifest,
    gitignore,
    indexnow_key,
    llms_full_txt,
    llms_txt,
    manifest_web,
    mcp_server_py,
    netlify_toml,
    not_found_html,
    package_json,
    react_entry,
    robots_txt,
    search_consoles,
    sitemap_xml,
    vite_config,
    webmcp_manifest,
)
from foundry.brief import lock_brief
from foundry.markup import css_text, favicon_svg, og_svg, site_facts, site_js, webgpu_js, webmcp_js
from foundry.pages import admin_js, render_pages
from foundry.runtime import contact_function, identity_signup_function, inbox_function, migration_sql, session_function
from foundry.spec import SiteSpec

STACKS = ("html", "astro", "react", "react-mui")


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _astro_page(html: str) -> str:
    payload = json.dumps(html)
    return f"---\nconst html = {payload};\n---\n<Fragment set:html={{html}} />\n"


def compile_project(spec: SiteSpec, output_dir: str | Path) -> dict:
    if spec.stack not in STACKS:
        raise ValueError(f"Unknown stack: {spec.stack}. Choose one of {', '.join(STACKS)}")
    spec.validate()
    spec.brief = lock_brief(spec)
    root = Path(output_dir)
    public = root / "public"
    key = indexnow_key(spec)
    pages = render_pages(spec)
    pages["admin/index.html"] = pages["admin/index.html"].replace(
        "</body>",
        '  <script src="/js/admin.js" defer></script>\n</body>',
        1,
    )
    home = pages["index.html"]
    if spec.stack in ("react", "react-mui"):
        home = home.replace(
            "</body>",
            '  <script type="module" src="/src/main.jsx"></script>\n</body>',
            1,
        )
        pages["index.html"] = home

    files = {
        public / "css" / "site.css": css_text(spec),
        public / "js" / "site.js": site_js(),
        public / "js" / "webgpu.js": webgpu_js(),
        public / "js" / "webmcp.js": webmcp_js(),
        public / "js" / "admin.js": admin_js(),
        public / "favicon.svg": favicon_svg(spec),
        public / "og.svg": og_svg(spec),
        public / "robots.txt": robots_txt(spec),
        public / "sitemap.xml": sitemap_xml(spec),
        public / "llms.txt": llms_txt(spec),
        public / "llms-full.txt": llms_full_txt(spec),
        public / "ai.txt": ai_txt(spec),
        public / "404.html": not_found_html(spec),
        public / "manifest.webmanifest": manifest_web(spec),
        public / ".well-known" / "webmcp.json": webmcp_manifest(spec),
        public / "api" / "site.json": json.dumps(site_facts(spec), indent=2) + "\n",
        public / "api" / "ax.json": ax_manifest(spec),
        public / "api" / "search-consoles.json": search_consoles(spec, key),
        public / f"{key}.txt": key + "\n",
        root / "netlify.toml": netlify_toml(spec),
        root / "mcp" / "server.py": mcp_server_py(spec),
        root / ".gitignore": gitignore(),
        root / "audit" / "page.html": home,
        root / "audit" / "work.html": pages["work.html"],
        root / "audit" / "about.html": pages["about.html"],
        root / "audit" / "contact.html": pages["contact.html"],
        root / "package.json": package_json(spec),
        root / "netlify" / "functions" / "contact.mjs": contact_function(),
        root / "netlify" / "functions" / "inbox.mjs": inbox_function(),
        root / "netlify" / "functions" / "session.mjs": session_function(),
        root / "netlify" / "functions" / "identity-signup.mjs": identity_signup_function(),
        root / "netlify" / "database" / "migrations" / "20261005000000_create_leads.sql": migration_sql(),
    }
    if spec.stack == "html":
        for name, html in pages.items():
            files[public / name] = html
    elif spec.stack == "astro":
        files[root / "astro.config.mjs"] = astro_config(spec)
        for name, html in pages.items():
            astro_name = "index.astro" if name == "index.html" else name.replace(".html", ".astro")
            files[root / "src" / "pages" / astro_name] = _astro_page(html)
    else:
        files[root / "vite.config.js"] = vite_config()
        files[root / "src" / "main.jsx"] = react_entry(spec)
        for name, html in pages.items():
            files[root / name] = html

    for path, text in files.items():
        _write(path, text)

    return {
        "output_dir": str(root),
        "stack": spec.stack,
        "preset": spec.brief["id"],
        "template": spec.template,
        "theme": spec.theme,
        "files": sorted(str(path.relative_to(root)) for path in files),
        "canonical": spec.canonical("/"),
        "family": spec.brief.get("family") or "software",
        "name": spec.brief.get("name") or spec.name,
        "colors": {
            "bg": (spec.brief.get("colors") or {}).get("bg", ""),
            "accent": (spec.brief.get("colors") or {}).get("accent", ""),
            "text": (spec.brief.get("colors") or {}).get("text", ""),
        },
        "publish": "public" if spec.stack == "html" else "dist",
    }
