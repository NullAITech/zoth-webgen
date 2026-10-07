import json
import py_compile
from pathlib import Path

import pytest

from foundry import STACKS, SiteSpec, audit_project, compile_project
from foundry.spec import THEMES
from mcp_server import handle_request


@pytest.mark.parametrize("stack", STACKS)
@pytest.mark.parametrize("theme", list(THEMES))
def test_compile_and_audit_every_stack(stack, theme, tmp_path):
    spec = SiteSpec.from_mapping({
        "template": "documentation-hub",
        "stack": stack,
        "theme": theme,
        "name": "Northwind Docs",
        "site_url": "https://docs.example.com",
        "google_site_verification": "google-token",
        "bing_site_verification": "bing-token",
    })
    compiled = compile_project(spec, tmp_path)
    report = audit_project(tmp_path)
    assert compiled["stack"] == stack
    assert report["healthy"], [item for item in report["checks"] if not item["ok"]]
    assert report["score"] == 100
    page = (tmp_path / "audit" / "page.html").read_text(encoding="utf-8")
    assert "google-token" in page
    assert "bing-token" in page
    assert "Northwind Docs" in page
    robots = (tmp_path / "public" / "robots.txt").read_text(encoding="utf-8")
    assert "PerplexityBot" in robots
    assert "Sitemap: https://docs.example.com/sitemap.xml" in robots
    py_compile.compile(str(tmp_path / "mcp" / "server.py"), doraise=True)
    if stack == "html":
        assert (tmp_path / "public" / "index.html").is_file()
        assert 'publish = "public"' in (tmp_path / "netlify.toml").read_text(encoding="utf-8")
    elif stack == "astro":
        astro = (tmp_path / "src" / "pages" / "index.astro").read_text(encoding="utf-8")
        assert "set:html={html}" in astro
        assert (tmp_path / "src" / "pages" / "contact.astro").is_file()
        assert '"astro"' in (tmp_path / "package.json").read_text(encoding="utf-8")
    elif stack == "react-mui":
        entry = (tmp_path / "src" / "main.jsx").read_text(encoding="utf-8")
        assert "@mui/material" in entry
        assert "unsafe-inline" in (tmp_path / "netlify.toml").read_text(encoding="utf-8")
    else:
        assert (tmp_path / "src" / "main.jsx").is_file()
        assert "unsafe-inline" not in (tmp_path / "netlify.toml").read_text(encoding="utf-8")


def test_catalog_preset_is_locked_before_files_exist(tmp_path):
    from foundry.brief import load_catalog
    catalog = load_catalog()
    assert catalog["count"] >= 150
    spec = SiteSpec.from_mapping({
        "preset": "Hampton-Roads-Lawn-Care",
        "stack": "html",
        "site_url": "https://lawns.example.com",
    })
    compiled = compile_project(spec, tmp_path)
    assert compiled["preset"] == "Hampton-Roads-Lawn-Care"
    home = (tmp_path / "public" / "index.html").read_text(encoding="utf-8")
    contact = (tmp_path / "public" / "contact.html").read_text(encoding="utf-8")
    css = (tmp_path / "public" / "css" / "site.css").read_text(encoding="utf-8")
    assert "Hampton Roads Lawn Care" in home
    assert "555-" not in home
    assert "writes the quote before the work is booked" in home or "writes the price after the form" in home or "written reply" in home
    assert "/.netlify/functions/contact" in contact
    assert "#34d399" in css or "#34D399" in css
    assert (tmp_path / "netlify" / "functions" / "inbox.mjs").is_file()
    assert "CREATE TABLE leads" in (tmp_path / "netlify" / "database" / "migrations" / "20261005000000_create_leads.sql").read_text(encoding="utf-8")
    report = audit_project(tmp_path)
    assert report["healthy"], [item for item in report["checks"] if not item["ok"]]
    missing = tmp_path / "does-not-exist"
    bad = SiteSpec.from_mapping({
        "preset": "not-a-real-preset",
        "stack": "html",
        "site_url": "https://lawns.example.com",
    })
    with pytest.raises(ValueError, match="Unknown preset"):
        compile_project(bad, missing)
    assert not missing.exists()


def test_custom_description_replaces_lede(tmp_path):
    sentence = "This page explains how a local bakery posts its hours, its address, and the bread it bakes each morning."
    spec = SiteSpec.from_mapping({
        "template": "biomorphic-neuro-shop",
        "stack": "html",
        "name": "Morning Oven",
        "site_url": "https://oven.example.com",
        "description": sentence,
    })
    compile_project(spec, tmp_path)
    page = (tmp_path / "public" / "index.html").read_text(encoding="utf-8")
    assert sentence in page
    assert audit_project(tmp_path)["healthy"]


def test_shipped_mcp_answers_faq(tmp_path):
    spec = SiteSpec(template="saas-dashboard", stack="html", name="Latency Desk", site_url="https://latency.example.com")
    compile_project(spec, tmp_path)
    import importlib.util
    server_path = tmp_path / "mcp" / "server.py"
    spec_mod = importlib.util.spec_from_file_location("site_mcp", server_path)
    module = importlib.util.module_from_spec(spec_mod)
    spec_mod.loader.exec_module(module)
    listed = module.respond({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    names = [tool["name"] for tool in listed["result"]["tools"]]
    assert names == ["get_site_summary", "answer_question"]
    answer = module.respond({
        "jsonrpc": "2.0",
        "id": 2,
        "method": "tools/call",
        "params": {"name": "answer_question", "arguments": {"id": "does-it-send-telemetry"}},
    })
    payload = json.loads(answer["result"]["content"][0]["text"])
    assert payload["found"] is True
    assert "No." in payload["answer"]


def test_foundry_mcp_tool(tmp_path):
    req = {
        "jsonrpc": "2.0",
        "id": 9,
        "method": "tools/call",
        "params": {
            "name": "webgen_compile_project",
            "arguments": {
                "template": "ai-swarm-console",
                "stack": "react",
                "output_dir": str(tmp_path),
                "site_url": "https://swarm.example.com",
            },
        },
    }
    res = handle_request(req)
    body = json.loads(res["result"]["content"][0]["text"])
    assert body["audit"]["healthy"] is True
    assert (tmp_path / "index.html").is_file()
    assert (tmp_path / "public" / ".well-known" / "webmcp.json").is_file()


def test_compile_endpoint():
    import json as json_mod
    import threading
    from http.server import ThreadingHTTPServer
    import urllib.request
    from server import WebGenHandler

    server = ThreadingHTTPServer(("127.0.0.1", 0), WebGenHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        payload = json_mod.dumps({
            "template": "cyberpunk-portfolio",
            "stack": "astro",
            "theme": "cyberpunk",
            "name": "Archon",
            "site_url": "https://archon.example.com",
        }).encode("utf-8")
        request = urllib.request.Request(
            f"http://127.0.0.1:{server.server_port}/api/compile",
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(request) as response:
            data = json_mod.loads(response.read().decode("utf-8"))
        assert data["audit"]["healthy"] is True
        assert "Archon" in data["html"]
        assert data["stack"] == "astro"
        assert "<style>" in data["html"]
        assert 'href="/css/site.css"' not in data["html"]
    finally:
        server.shutdown()
        server.server_close()
