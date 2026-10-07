"""File-level checks for the search, answer, agent, and document invariants."""

from __future__ import annotations

import json
import re
from html.parser import HTMLParser
from pathlib import Path


def _contrast(fg: str, bg: str) -> float:
    def channel(value: int) -> float:
        scaled = value / 255
        if scaled <= 0.04045:
            return scaled / 12.92
        return ((scaled + 0.055) / 1.055) ** 2.4

    def luminance(color: str) -> float:
        hex_color = color.lstrip("#")
        red = int(hex_color[0:2], 16)
        green = int(hex_color[2:4], 16)
        blue = int(hex_color[4:6], 16)
        return 0.2126 * channel(red) + 0.7152 * channel(green) + 0.0722 * channel(blue)

    left = luminance(fg)
    right = luminance(bg)
    lighter, darker = max(left, right), min(left, right)
    return (lighter + 0.05) / (darker + 0.05)


class _Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.h1 = 0
        self.has_main = False
        self.has_skip = False
        self.has_canonical = False
        self.has_description = False
        self.has_viewport = False
        self.has_robots = False
        self.og = set()
        self.twitter = False
        self.json_ld = []
        self.img_missing_alt = 0
        self.scripts = []
        self.stylesheet = False
        self.lang = ""
        self._capture_json = False
        self._json_buf = []
        self.title = ""
        self._capture_title = False
        self.description = ""

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag == "html":
            self.lang = data.get("lang", "")
        elif tag == "h1":
            self.h1 += 1
        elif tag == "main" and data.get("id") == "main":
            self.has_main = True
        elif tag == "a" and data.get("href") == "#main" and "skip" in data.get("class", ""):
            self.has_skip = True
        elif tag == "link" and data.get("rel") == "canonical" and str(data.get("href", "")).startswith("https://"):
            self.has_canonical = True
        elif tag == "link" and data.get("rel") == "stylesheet":
            self.stylesheet = True
        elif tag == "meta" and data.get("name") == "description" and data.get("content"):
            self.has_description = True
            self.description = data["content"]
        elif tag == "meta" and data.get("name") == "viewport" and "width=device-width" in data.get("content", ""):
            self.has_viewport = True
        elif tag == "meta" and data.get("name") == "robots" and "index" in data.get("content", ""):
            self.has_robots = True
        elif tag == "meta" and data.get("property", "").startswith("og:"):
            self.og.add(data.get("property"))
        elif tag == "meta" and data.get("name") == "twitter:card":
            self.twitter = True
        elif tag == "img" and "alt" not in data:
            self.img_missing_alt += 1
        elif tag == "script":
            kind = data.get("type", "")
            if kind == "application/ld+json":
                self._capture_json = True
                self._json_buf = []
            elif kind == "application/json":
                return
            else:
                src = data.get("src", "")
                self.scripts.append((kind, src, "defer" in data or kind == "module"))
        elif tag == "title":
            self._capture_title = True

    def handle_endtag(self, tag):
        if tag == "script" and self._capture_json:
            self.json_ld.append("".join(self._json_buf))
            self._capture_json = False
        if tag == "title":
            self._capture_title = False

    def handle_data(self, data):
        if self._capture_json:
            self._json_buf.append(data)
        if self._capture_title:
            self.title += data


def _check(results: list, name: str, ok: bool, detail: str) -> None:
    results.append({"name": name, "ok": bool(ok), "detail": detail})


def audit_project(output_dir: str | Path) -> dict:
    root = Path(output_dir)
    results = []
    page_path = root / "audit" / "page.html"
    css_path = root / "public" / "css" / "site.css"
    robots = root / "public" / "robots.txt"
    sitemap = root / "public" / "sitemap.xml"
    llms = root / "public" / "llms.txt"
    full = root / "public" / "llms-full.txt"
    webmcp = root / "public" / ".well-known" / "webmcp.json"
    site_json = root / "public" / "api" / "site.json"
    ax_path = root / "public" / "api" / "ax.json"
    consoles = root / "public" / "api" / "search-consoles.json"
    toml = root / "netlify.toml"
    mcp = root / "mcp" / "server.py"
    gpu = root / "public" / "js" / "webgpu.js"

    _check(results, "page", page_path.is_file(), "audit/page.html exists")
    if not page_path.is_file():
        return _score(results)

    html = page_path.read_text(encoding="utf-8")
    parser = _Page()
    parser.feed(html)
    _check(results, "doctype", html.lower().startswith("<!doctype html>"), "HTML5 doctype")
    _check(results, "lang", bool(parser.lang), "html lang is set")
    _check(results, "charset", "charset=\"utf-8\"" in html or "charset=utf-8" in html, "utf-8 charset")
    _check(results, "viewport", parser.has_viewport, "viewport width")
    _check(results, "title", 15 <= len(parser.title.strip()) <= 70, f"title length {len(parser.title.strip())}")
    _check(results, "description", parser.has_description and 50 <= len(parser.description) <= 160, "meta description length")
    _check(results, "canonical", parser.has_canonical, "absolute canonical")
    _check(results, "robots-meta", parser.has_robots, "index,follow")
    _check(results, "one-h1", parser.h1 == 1, f"h1 count {parser.h1}")
    _check(results, "skip", parser.has_skip, "skip link")
    _check(results, "main", parser.has_main, "main landmark")
    _check(results, "open-graph", {"og:title", "og:description", "og:url", "og:type"} <= parser.og, "Open Graph fields")
    _check(results, "twitter", parser.twitter, "Twitter card")
    _check(results, "stylesheet", parser.stylesheet, "CSS file, not a style block required")
    _check(results, "images", parser.img_missing_alt == 0, "images have alt when present")
    deferred = all(item[2] for item in parser.scripts)
    _check(results, "scripts", deferred and any(src.endswith("webgpu.js") for _kind, src, _ok in parser.scripts), "scripts defer")

    graph_ok = False
    types = set()
    if parser.json_ld:
        try:
            graph = json.loads(parser.json_ld[0])
            types = {node.get("@type") for node in graph.get("@graph", [])}
            graph_ok = {"Organization", "WebSite", "WebPage", "FAQPage", "BreadcrumbList"} <= types
        except json.JSONDecodeError:
            graph_ok = False
    _check(results, "schema", graph_ok, "schema.org graph")

    facts = {}
    if site_json.is_file():
        facts = json.loads(site_json.read_text(encoding="utf-8"))
    questions_on_page = all(item["question"] in html and item["answer"] in html for item in facts.get("faqs", []))
    _check(results, "faq-visible", bool(facts.get("faqs")) and questions_on_page, "FAQ text is in the HTML")

    robots_text = robots.read_text(encoding="utf-8") if robots.is_file() else ""
    _check(results, "sitemap-decl", "Sitemap: https://" in robots_text, "robots names a sitemap")
    _check(results, "perplexity", "User-agent: PerplexityBot" in robots_text and "Allow: /" in robots_text, "PerplexityBot allowed")
    _check(results, "googlebot", "User-agent: Googlebot" in robots_text, "Googlebot named")
    _check(results, "bingbot", "User-agent: Bingbot" in robots_text, "Bingbot named")
    _check(results, "llms", llms.is_file() and llms.read_text(encoding="utf-8").startswith("# "), "llms.txt index")
    _check(results, "llms-full", full.is_file() and "## Answers" in full.read_text(encoding="utf-8"), "llms-full.txt")
    _check(results, "sitemap-file", sitemap.is_file() and "<loc>https://" in sitemap.read_text(encoding="utf-8"), "sitemap loc")

    tools = []
    if webmcp.is_file():
        tools = json.loads(webmcp.read_text(encoding="utf-8")).get("tools", [])
    tool_names = {tool.get("name") for tool in tools}
    _check(results, "webmcp", {"get_site_summary", "answer_question"} <= tool_names, "WebMCP tools")
    _check(results, "mcp", mcp.is_file() and "answer_question" in mcp.read_text(encoding="utf-8"), "stdio MCP server")
    gpu_text = gpu.read_text(encoding="utf-8") if gpu.is_file() else ""
    _check(results, "webgpu", "navigator.gpu" in gpu_text and "requestAdapter" in gpu_text, "WebGPU feature detect")
    css = css_path.read_text(encoding="utf-8") if css_path.is_file() else ""
    _check(results, "reduced-motion", "prefers-reduced-motion" in css, "reduced motion")

    colors = dict(re.findall(r"--(bg|text|muted|accent|accent-ink):\s*(#[0-9A-Fa-f]{6})", css))
    contrast_ok = False
    if {"bg", "text", "muted", "accent", "accent-ink"} <= set(colors):
        contrast_ok = (
            _contrast(colors["text"], colors["bg"]) >= 4.5
            and _contrast(colors["muted"], colors["bg"]) >= 4.5
            and _contrast(colors["accent-ink"], colors["accent"]) >= 4.5
        )
    _check(results, "contrast", contrast_ok, "body, muted, and button contrast")

    toml_text = toml.read_text(encoding="utf-8") if toml.is_file() else ""
    _check(results, "netlify", "[build]" in toml_text and "Content-Security-Policy" in toml_text and "X-Frame-Options" in toml_text, "Netlify build and headers")
    _check(results, "consoles", consoles.is_file() and "indexnow" in consoles.read_text(encoding="utf-8"), "Search Console slots")
    ax = json.loads(ax_path.read_text(encoding="utf-8")) if ax_path.is_file() else {}
    _check(results, "ax", ax.get("healthy") is True and ax.get("score") == 100, "AX manifest")

    contact = ""
    for candidate in (
        root / "public" / "contact.html",
        root / "contact.html",
        root / "src" / "pages" / "contact.astro",
    ):
        if candidate.is_file():
            contact = candidate.read_text(encoding="utf-8")
            break
    _check(results, "contact-form", "/.netlify/functions/contact" in contact and "company_website" in contact, "contact form posts to the function")
    function = (root / "netlify" / "functions" / "contact.mjs").read_text(encoding="utf-8") if (root / "netlify" / "functions" / "contact.mjs").is_file() else ""
    _check(results, "blobs", "getStore" in function and '"leads"' in function, "contact function writes Netlify Blobs")
    _check(results, "database", "getDatabase" in function and "INSERT INTO leads" in function, "contact function writes Netlify Database")
    inbox = (root / "netlify" / "functions" / "inbox.mjs").read_text(encoding="utf-8") if (root / "netlify" / "functions" / "inbox.mjs").is_file() else ""
    _check(results, "identity", "getUser" in inbox and "admin" in inbox, "inbox requires an Identity admin")
    migration = root / "netlify" / "database" / "migrations" / "20261005000000_create_leads.sql"
    _check(results, "migration", migration.is_file() and "CREATE TABLE leads" in migration.read_text(encoding="utf-8"), "database migration")
    _check(results, "functions-toml", "[functions]" in toml_text, "netlify.toml functions directory")
    sitemap_text = sitemap.read_text(encoding="utf-8") if sitemap.is_file() else ""
    _check(results, "sitemap-pages", "/contact" in sitemap_text and "/about" in sitemap_text, "sitemap lists the public pages")
    return _score(results)


def _score(results: list) -> dict:
    passed = sum(1 for item in results if item["ok"])
    total = len(results) or 1
    return {
        "score": round(100 * passed / total),
        "passed": passed,
        "total": len(results),
        "healthy": passed == len(results) and len(results) > 0,
        "checks": results,
    }
