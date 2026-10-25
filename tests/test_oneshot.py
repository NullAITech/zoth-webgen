import json
import threading
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

from foundry.oneshot import (
    list_production_templates,
    match_best_template,
    remix_production_template,
    synthesize_oneshot,
)
from server import WebGenHandler


def test_list_and_match_production_templates():
    templates = list_production_templates()
    assert len(templates) >= 30
    ids = {t["id"] for t in templates}
    assert "jwt-inspector-guard" in ids
    assert "aeo-graph-engine" in ids

    matched_jwt = match_best_template("Zero-egress JWT token decoder and API security vulnerability scanner")
    assert matched_jwt["production_template"] == "jwt-inspector-guard"

    matched_web3 = match_best_template("Solana NFT minting launchpad and token pass")
    assert matched_web3["template"] == "solana-web3-mint"


def test_oneshot_remix_mode(tmp_path):
    res = synthesize_oneshot({
        "idea": "Real-time JWT security analyzer and token claim verifier for enterprise APIs",
        "name": "TokenShield Pro",
        "mode": "remix",
        "production_template": "jwt-inspector-guard",
        "shader": "braille",
        "custom_headline": "TokenShield Pro — Zero-Egress JWT Security Guard",
        "custom_cta": "Inspect Token Now",
        "custom_image": "https://nullai.tech/DarkMode-NullAI-Icon.png",
        "accent_color": "#00F0FF",
        "output_dir": str(tmp_path / "tokenshield"),
    })
    assert res["mode"] == "remix"
    assert res["audit"]["healthy"] is True
    out_index = Path(res["publish_dir"]) / "index.html"
    assert out_index.is_file()
    html_text = out_index.read_text(encoding="utf-8")
    assert "TokenShield Pro — Zero-Egress JWT Security Guard" in html_text
    assert "Inspect Token Now" in html_text
    assert "uncommon-web-canvas" in html_text
    assert "#00F0FF" in html_text
    assert (Path(res["publish_dir"]) / "robots.txt").is_file()
    assert (Path(res["publish_dir"]) / "sitemap.xml").is_file()
    assert (Path(res["publish_dir"]) / "llms.txt").is_file()


def test_oneshot_foundry_mode(tmp_path):
    res = synthesize_oneshot({
        "idea": "Local Norfolk emergency plumbing and HVAC repair service with written quotes",
        "name": "Norfolk Rapid Flow",
        "mode": "foundry",
        "shader": "dither",
        "output_dir": str(tmp_path / "norfolk-flow"),
    })
    assert res["mode"] == "foundry"
    assert res["audit"]["healthy"] is True
    assert res["audit"]["score"] == 100
    assert "Norfolk Rapid Flow" in res["html"]


def test_oneshot_http_endpoints(tmp_path):
    server = ThreadingHTTPServer(("127.0.0.1", 0), WebGenHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{server.server_port}/api/production-templates") as resp:
            data = json.loads(resp.read().decode("utf-8"))
            assert data["count"] >= 30
            assert "braille" in data["shaders"]

        req_body = json.dumps({
            "idea": "3D metallic coin and badge generator for gaming communities",
            "name": "MintForge 3D",
            "mode": "remix",
            "production_template": "badge3d-coin-generator",
            "shader": "constellation",
            "output_dir": str(tmp_path / "mintforge"),
        }).encode("utf-8")
        req = urllib.request.Request(
            f"http://127.0.0.1:{server.server_port}/api/oneshot",
            data=req_body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            out = json.loads(resp.read().decode("utf-8"))
            assert out["mode"] == "remix"
            assert "MintForge 3D" in out["html"]
    finally:
        server.shutdown()
        server.server_close()
