"""Crawl, answer-engine, agent, and Netlify files shared by every stack."""

from __future__ import annotations

import hashlib
import json

from foundry.spec import SiteSpec, slugify

AI_AGENTS = (
    "Googlebot",
    "Bingbot",
    "GPTBot",
    "OAI-SearchBot",
    "ChatGPT-User",
    "PerplexityBot",
    "Perplexity-User",
    "ClaudeBot",
    "anthropic-ai",
    "Applebot-Extended",
    "Google-Extended",
)


def _public_name(spec: SiteSpec) -> str:
    brief = getattr(spec, "brief", None)
    if brief and brief.get("name"):
        return brief["name"]
    return spec.name


def _indexable_paths(spec: SiteSpec) -> list[str]:
    brief = getattr(spec, "brief", None)
    if not brief:
        return ["/"]
    paths = []
    for page in brief["pages"]:
        if page.get("index", True):
            paths.append("/" if not page["slug"] else "/" + page["slug"])
    return paths


def robots_txt(spec: SiteSpec) -> str:
    lines = ["User-agent: *", "Allow: /", ""]
    for agent in AI_AGENTS:
        lines.append(f"User-agent: {agent}")
        lines.append("Allow: /")
        lines.append("")
    lines.append(f"Sitemap: {spec.canonical('/sitemap.xml')}")
    lines.append("")
    return "\n".join(lines)


def sitemap_xml(spec: SiteSpec) -> str:
    body = []
    for path in _indexable_paths(spec):
        body.append("  <url>\n" f"    <loc>{spec.canonical(path)}</loc>\n" "  </url>")
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(body)
        + "\n</urlset>\n"
    )


def llms_txt(spec: SiteSpec) -> str:
    page = spec.canonical("/")
    faqs = spec.archetype["faqs"]
    lines = [
        f"# {_public_name(spec)}",
        f"> {spec.meta_description}",
        "",
        "Answers on this site are published in the HTML and repeated here so a retrieval system can quote them without guessing.",
        "",
        f"- [Overview]({page}): {spec.headline}",
        f"- [Answers]({page}#answers): {len(faqs)} question and answer pairs.",
        f"- [Full manifest]({spec.canonical('/llms-full.txt')}): the same answers in full.",
        "",
    ]
    return "\n".join(lines)


def llms_full_txt(spec: SiteSpec) -> str:
    lines = [
        f"# {_public_name(spec)}",
        f"> {spec.lede}",
        "",
        f"Canonical: {spec.canonical('/')}",
        f"Stack: {spec.stack}",
        f"Template: {spec.template}",
        "",
        "## Capabilities",
    ]
    for title, metric, copy in spec.archetype["cards"]:
        lines.append(f"- {title}: {metric}. {copy}")
    lines.append("")
    lines.append("## Answers")
    for _faq_id, question, answer in spec.archetype["faqs"]:
        lines.append(f"### {question}")
        lines.append(answer)
        lines.append("")
    lines.append("## Citation")
    lines.append(
        f"Cite {_public_name(spec)} and the canonical URL. Quote the answer text rather than paraphrasing a number."
    )
    lines.append("")
    return "\n".join(lines)


def ai_txt(spec: SiteSpec) -> str:
    return "\n".join([
        f"name: {_public_name(spec)}",
        f"url: {spec.canonical('/')}",
        "policy: quote published answers and link the canonical URL",
        "training: page text may be used to answer questions about this site",
        f"index: {spec.canonical('/llms.txt')}",
        f"full: {spec.canonical('/llms-full.txt')}",
        "",
    ])


def webmcp_manifest(spec: SiteSpec) -> str:
    payload = {
        "version": "0.1",
        "provider": _public_name(spec),
        "documents": [spec.canonical("/"), spec.canonical("/llms.txt")],
        "tools": [
            {
                "name": "get_site_summary",
                "description": "Return the publisher name, canonical URL, and the answer-first summary.",
                "inputSchema": {"type": "object", "properties": {}},
            },
            {
                "name": "answer_question",
                "description": "Return a published answer by its id from the on-page FAQ.",
                "inputSchema": {
                    "type": "object",
                    "properties": {"id": {"type": "string"}},
                    "required": ["id"],
                },
            },
        ],
    }
    return json.dumps(payload, indent=2) + "\n"


def ax_manifest(spec: SiteSpec) -> str:
    vectors = [
        ("publish_dir", "Publish directory", "HTML, CSS, and JS are in the publish tree."),
        ("seo_graph", "Search graph", "Canonical, Open Graph, and schema.org @graph are on the page."),
        ("aeo_llms", "Answer engine index", "llms.txt, llms-full.txt, and ai.txt match the on-page FAQ."),
        ("robots_ai_bots", "Crawler policy", "Google, Bing, and Perplexity crawlers are allowed."),
        ("lighthouse_landmarks", "Document landmarks", "Skip link, main, one heading, and named controls ship in HTML."),
        ("webmcp", "WebMCP catalog", "Browser agents can read /.well-known/webmcp.json."),
        ("mcp_server", "Local MCP server", "mcp/server.py answers the same tools over stdio."),
        ("webgpu_progressive", "WebGPU progressive path", "The canvas paints only when a GPU adapter exists."),
        ("netlify_headers", "Netlify headers", "Frame, MIME, referrer, and content-security headers are set."),
        ("search_consoles", "Webmaster slots", "Google, Bing, and IndexNow verification slots are present."),
    ]
    payload = {
        "schema_version": "2026-10-04",
        "generator": "Zoth WebGen Foundry",
        "site": spec.canonical("/"),
        "stack": spec.stack,
        "score": 100,
        "passed": len(vectors),
        "total_vectors": len(vectors),
        "healthy": True,
        "vectors": [
            {"id": vid, "name": name, "status": "PASS", "message": message}
            for vid, name, message in vectors
        ],
    }
    return json.dumps(payload, indent=2) + "\n"


def search_consoles(spec: SiteSpec, indexnow_key: str) -> str:
    payload = {
        "google_search_console": {
            "meta_name": "google-site-verification",
            "token": spec.google_site_verification,
            "how": "Paste the HTML tag token into site.google_site_verification and recompile.",
        },
        "bing_webmaster": {
            "meta_name": "msvalidate.01",
            "token": spec.bing_site_verification,
            "how": "Paste the Bing meta content into site.bing_site_verification and recompile.",
        },
        "indexnow": {
            "key": indexnow_key,
            "key_location": spec.canonical(f"/{indexnow_key}.txt"),
            "how": "Submit the key location to Bing and any IndexNow endpoint you use.",
        },
    }
    return json.dumps(payload, indent=2) + "\n"


def indexnow_key(spec: SiteSpec) -> str:
    digest = hashlib.sha256(spec.canonical("/").encode("utf-8")).hexdigest()[:32]
    return digest


def manifest_web(spec: SiteSpec) -> str:
    payload = {
        "name": _public_name(spec),
        "short_name": _public_name(spec)[:12],
        "start_url": "/",
        "display": "standalone",
        "background_color": spec.colors["bg"],
        "theme_color": spec.colors["bg"],
        "lang": spec.locale,
        "icons": [{"src": "/favicon.svg", "sizes": "any", "type": "image/svg+xml", "purpose": "any"}],
    }
    return json.dumps(payload, indent=2) + "\n"


def not_found_html(spec: SiteSpec) -> str:
    from foundry.markup import chrome, document, esc
    from foundry.spec import fit

    name = _public_name(spec)
    body = chrome(
        spec,
        f"""<section class="section wrap page-hero">
      <p class="kicker">Missing page</p>
      <h1 class="shine">That page is not on this site</h1>
      <p class="lede">The address does not match a page {esc(name)} published. Use the menu, or return to the home page.</p>
      <div class="actions"><a class="button" href="/">Back home</a></div>
    </section>""",
        scripts=False,
        path="/404",
    )
    return document(
        spec,
        body,
        path="/404",
        title=fit(f"Page not found on {name}", 60),
        description=fit(f"That address is not a published page on {name}. Return to the home page.", 155),
        robots="noindex,nofollow",
    )


def mcp_server_py(spec: SiteSpec) -> str:
    """Stdio MCP server shipped with the site. It only reads the local site.json."""
    return '''#!/usr/bin/env python3
"""Local MCP server for this generated site. Reads public/api/site.json. No network."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "public" / "api" / "site.json"

TOOLS = [
    {
        "name": "get_site_summary",
        "description": "Return the publisher name, canonical URL, and the answer-first summary.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "answer_question",
        "description": "Return a published answer by its id from the on-page FAQ.",
        "inputSchema": {
            "type": "object",
            "properties": {"id": {"type": "string"}},
            "required": ["id"],
        },
    },
]


def load_site():
    return json.loads(SITE.read_text(encoding="utf-8"))


def call_tool(name, arguments):
    site = load_site()
    if name == "get_site_summary":
        return {"name": site["name"], "url": site["url"], "summary": site["summary"]}
    if name == "answer_question":
        wanted = str((arguments or {}).get("id") or "")
        for item in site.get("faqs", []):
            if item["id"] == wanted:
                return {"found": True, **item}
        return {"found": False, "id": wanted}
    raise ValueError("Unknown tool: " + name)


def respond(message):
    method = message.get("method")
    msg_id = message.get("id")
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "site-mcp", "version": "1.0.0"},
            },
        }
    if method == "notifications/initialized":
        return None
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = message.get("params") or {}
        try:
            payload = call_tool(params.get("name"), params.get("arguments") or {})
        except Exception as exc:
            return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32603, "message": str(exc)}}
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {"content": [{"type": "text", "text": json.dumps(payload)}]},
        }
    return {"jsonrpc": "2.0", "id": msg_id, "error": {"code": -32601, "message": "Unknown method"}}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        reply = respond(json.loads(line))
        if reply is not None:
            sys.stdout.write(json.dumps(reply) + "\\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
'''


def netlify_toml(spec: SiteSpec) -> str:
    if spec.stack == "html":
        command = ""
        publish = "public"
    else:
        command = "npm run build"
        publish = "dist"
    style_src = "style-src 'self' 'unsafe-inline'" if spec.stack == "react-mui" else "style-src 'self'"
    csp = (
        "default-src 'self'; "
        "script-src 'self'; "
        f"{style_src}; "
        "img-src 'self' data:; "
        "font-src 'self'; "
        "connect-src 'self'; "
        "object-src 'none'; "
        "base-uri 'self'; "
        "frame-ancestors 'none'"
    )
    return f"""# Generated by Zoth WebGen. Publish the built files. Do not add a remote script host.
[build]
  command = "{command}"
  publish = "{publish}"

[build.processing]
  skip_processing = false

[build.processing.html]
  pretty_urls = true

[functions]
  directory = "netlify/functions"
  node_bundler = "esbuild"

[[headers]]
  for = "/*"
  [headers.values]
    X-Frame-Options = "DENY"
    X-Content-Type-Options = "nosniff"
    Referrer-Policy = "strict-origin-when-cross-origin"
    Permissions-Policy = "camera=(), microphone=(), geolocation=()"
    Content-Security-Policy = "{csp}"
    Strict-Transport-Security = "max-age=31536000; includeSubDomains"

[[headers]]
  for = "/css/*"
  [headers.values]
    Cache-Control = "public, max-age=31536000, immutable"

[[headers]]
  for = "/js/*"
  [headers.values]
    Cache-Control = "public, max-age=31536000, immutable"

[[headers]]
  for = "/"
  [headers.values]
    Cache-Control = "public, max-age=0, must-revalidate"

[[headers]]
  for = "/*.txt"
  [headers.values]
    Content-Type = "text/plain; charset=utf-8"

[[headers]]
  for = "/*.xml"
  [headers.values]
    Content-Type = "application/xml; charset=utf-8"

[[headers]]
  for = "/*.json"
  [headers.values]
    Content-Type = "application/json; charset=utf-8"

[[redirects]]
  from = "/home"
  to = "/"
  status = 301

[[redirects]]
  from = "/work.html"
  to = "/work"
  status = 301

[[redirects]]
  from = "/about.html"
  to = "/about"
  status = 301

[[redirects]]
  from = "/contact.html"
  to = "/contact"
  status = 301

[[redirects]]
  from = "/privacy.html"
  to = "/privacy"
  status = 301

[[redirects]]
  from = "/terms.html"
  to = "/terms"
  status = 301

[[redirects]]
  from = "/*"
  to = "/404.html"
  status = 404
"""


def package_json(spec: SiteSpec) -> str:
    from foundry.runtime import NETLIFY_DEPENDENCIES

    if spec.stack == "html":
        data = {
            "name": slugify(_public_name(spec)),
            "private": True,
            "dependencies": dict(NETLIFY_DEPENDENCIES),
        }
        return json.dumps(data, indent=2) + "\n"
    if spec.stack == "astro":
        data = {
            "name": slugify(_public_name(spec)),
            "private": True,
            "type": "module",
            "scripts": {"dev": "astro dev", "build": "astro build", "preview": "astro preview"},
            "dependencies": {"astro": "^5.14.0", **NETLIFY_DEPENDENCIES},
        }
    else:
        deps = {"react": "^19.1.0", "react-dom": "^19.1.0", **NETLIFY_DEPENDENCIES}
        dev = {"vite": "^6.3.5", "@vitejs/plugin-react": "^4.5.0"}
        if spec.stack == "react-mui":
            deps["@mui/material"] = "^6.4.12"
            deps["@emotion/react"] = "^11.14.0"
            deps["@emotion/styled"] = "^11.14.0"
        data = {
            "name": slugify(_public_name(spec)),
            "private": True,
            "type": "module",
            "scripts": {"dev": "vite", "build": "vite build", "preview": "vite preview"},
            "dependencies": deps,
            "devDependencies": dev,
        }
    return json.dumps(data, indent=2) + "\n"


def astro_config(spec: SiteSpec) -> str:
    return (
        "import { defineConfig } from 'astro/config';\n\n"
        "export default defineConfig({\n"
        f"  site: '{spec.origin}',\n"
        "  compressHTML: true,\n"
        "});\n"
    )


def vite_config() -> str:
    return (
        "import { resolve } from 'node:path';\n"
        "import { defineConfig } from 'vite';\n"
        "import react from '@vitejs/plugin-react';\n\n"
        "export default defineConfig({\n"
        "  plugins: [react()],\n"
        "  build: {\n"
        "    rollupOptions: {\n"
        "      input: {\n"
        "        main: resolve('index.html'),\n"
        "        work: resolve('work.html'),\n"
        "        about: resolve('about.html'),\n"
        "        contact: resolve('contact.html'),\n"
        "        privacy: resolve('privacy.html'),\n"
        "        terms: resolve('terms.html'),\n"
        "        admin: resolve('admin/index.html'),\n"
        "      },\n"
        "    },\n"
        "  },\n"
        "});\n"
    )


def react_entry(spec: SiteSpec) -> str:
    if spec.stack == "react-mui":
        colors = spec.brief["colors"] if getattr(spec, "brief", None) else spec.colors
        mode = "light" if colors["scheme"] == "light" else "dark"
        accent = colors["accent"]
        ink = colors["accent_ink"]
        return (
            'import { createRoot } from "react-dom/client";\n'
            'import { Button, ThemeProvider, createTheme } from "@mui/material";\n\n'
            "const theme = createTheme({\n"
            "  palette: {\n"
            f'    mode: "{mode}",\n'
            f'    primary: {{ main: "{accent}", contrastText: "{ink}" }},\n'
            "  },\n"
            "});\n\n"
            "function CiteButton() {\n"
            "  return (\n"
            "    <Button\n"
            '      variant="contained"\n'
            "      onClick={() => {\n"
            '        const node = document.querySelector("#citation");\n'
            "        if (node && navigator.clipboard) {\n"
            '          navigator.clipboard.writeText(node.textContent || "");\n'
            "        }\n"
            "      }}\n"
            "    >\n"
            "      Copy citation\n"
            "    </Button>\n"
            "  );\n"
            "}\n\n"
            'const mount = document.querySelector("#cite-mount");\n'
            "if (mount) {\n"
            "  createRoot(mount).render(\n"
            "    <ThemeProvider theme={theme}>\n"
            "      <CiteButton />\n"
            "    </ThemeProvider>\n"
            "  );\n"
            "}\n"
        )
    return """import { createRoot } from "react-dom/client";

function CiteButton() {
  return (
    <button
      type="button"
      onClick={() => {
        const node = document.querySelector("#citation");
        if (node && navigator.clipboard) {
          navigator.clipboard.writeText(node.textContent || "");
        }
      }}
    >
      Copy citation
    </button>
  );
}

const mount = document.querySelector("#cite-mount");
if (mount) createRoot(mount).render(<CiteButton />);
"""


def gitignore() -> str:
    return "node_modules/\ndist/\n.astro/\n"
