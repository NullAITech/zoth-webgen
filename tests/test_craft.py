"""The craft module is the source the compiler and the studio skill share."""

from foundry import SiteSpec, audit_project, compile_project
from foundry.craft import cta, facts, is_boilerplate, plate_items


def test_unlocked_archetype_does_not_invent_metrics(tmp_path):
    from foundry import SiteSpec, compile_project
    compile_project(SiteSpec(template="saas-dashboard", stack="html", name="Latency Desk", site_url="https://latency.example.com"), tmp_path)
    home = (tmp_path / "public" / "index.html").read_text(encoding="utf-8")
    assert "12.4" not in home
    assert "No." in home


def test_contact_explains_what_happens_next(tmp_path):
    from foundry import SiteSpec, compile_project
    compile_project(SiteSpec.from_mapping({
        "preset": "blockfans",
        "stack": "html",
        "site_url": "https://block.example.com",
    }), tmp_path)
    contact = (tmp_path / "public" / "contact.html").read_text(encoding="utf-8")
    home = (tmp_path / "public" / "index.html").read_text(encoding="utf-8")
    assert "After you send" in contact
    assert "seed phrase" in contact.lower() or "seed phrase" in home
    assert "Do not send a seed phrase" in home


def test_two_presets_in_one_family_compile_different_sites(tmp_path):
    from foundry import SiteSpec, compile_project
    gas = tmp_path / "gas"
    built = tmp_path / "built"
    compile_project(SiteSpec.from_mapping({
        "preset": "757-gas-shop-app",
        "stack": "html",
        "site_url": "https://gas.example.com",
    }), gas)
    compile_project(SiteSpec.from_mapping({
        "preset": "bautista-built",
        "stack": "html",
        "site_url": "https://built.example.com",
    }), built)
    gas_home = (gas / "public" / "index.html").read_text(encoding="utf-8")
    built_home = (built / "public" / "index.html").read_text(encoding="utf-8")
    assert "Gas Shop" in gas_home
    assert "Bautista Built" in built_home
    assert 'data-motif="' in gas_home and 'data-motif="' in built_home
    assert gas_home != built_home
    gas_css = (gas / "public" / "css" / "site.css").read_text(encoding="utf-8")
    built_css = (built / "public" / "css" / "site.css").read_text(encoding="utf-8")
    gas_accent = gas_css.split("--accent:", 1)[1].split(";", 1)[0]
    built_accent = built_css.split("--accent:", 1)[1].split(";", 1)[0]
    assert gas_accent.strip() != built_accent.strip()


def test_boilerplate_catalog_voice_is_rejected():
    assert is_boilerplate("Rebrand and deploy Hampton Roads Lawn Care with tailored services catalog.", "Hampton")
    assert is_boilerplate("Getting Started with Create React App and a local toolchain today.", "App")
    assert not is_boilerplate(
        "This page explains how a local bakery posts its hours, its address, and the bread it bakes each morning.",
        "Morning Oven",
    )


def test_buttons_do_not_include_the_site_name():
    for family in ("service", "studio", "course", "game", "web3", "software"):
        label = cta(family)
        assert "Hampton" not in label
        assert len(label) < 24


def test_plate_is_not_the_offer_cards(tmp_path):
    spec = SiteSpec.from_mapping({
        "preset": "757-gas-shop-app",
        "stack": "html",
        "site_url": "https://gas.example.com",
    })
    compile_project(spec, tmp_path)
    home = (tmp_path / "public" / "index.html").read_text(encoding="utf-8")
    contact = (tmp_path / "public" / "contact.html").read_text(encoding="utf-8")
    assert "Where is the job?" in contact
    assert "When do you need it?" in contact
    assert "Request a quote" in home
    work = (tmp_path / "public" / "work.html").read_text(encoding="utf-8")
    privacy = (tmp_path / "public" / "privacy.html").read_text(encoding="utf-8")
    assert "How a job runs" in work
    assert 'class="section-head"' in work
    assert "What you type" in privacy
    assert 'class="policy"' in privacy
    assert "This page does not publish a price." in home
    assert "Rebrand and deploy" not in home
    assert 'data-family="service"' in home
    assert 'class="surface"' in home
    assert "og:image" in home
    og = (tmp_path / "public" / "og.svg").read_text(encoding="utf-8")
    assert "757 Gas Shop App" in og or "Gas Shop" in og
    assert audit_project(tmp_path)["score"] == 100


def test_course_syllabus_is_a_rail_in_css(tmp_path):
    spec = SiteSpec.from_mapping({
        "preset": "100-websites-in-30-days",
        "stack": "html",
        "site_url": "https://course.example.com",
    })
    compile_project(spec, tmp_path)
    css = (tmp_path / "public" / "css" / "site.css").read_text(encoding="utf-8")
    home = (tmp_path / "public" / "index.html").read_text(encoding="utf-8")
    assert 'data-family="course"' in home
    assert 'data-layout="rail"' in home
    assert "Ask for a seat" in home
    assert "How a job runs" not in home
    assert 'body[data-layout="rail"] .plate ol' in css
    assert [item[0] for item in plate_items("course", "Path")][0] == "Order"
    assert facts("course")[0][0] == "Order"
    assert audit_project(tmp_path)["score"] == 100
