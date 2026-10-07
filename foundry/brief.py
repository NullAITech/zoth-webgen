"""Lock a site brief before any file is written."""

from __future__ import annotations

import json
import re
from pathlib import Path

from foundry.craft import (
    DUMPED_ACCENTS,
    DUMPED_SHELL,
    family_of,
    focus_phrase,
    headline,
    is_boilerplate,
    motif_of,
    palette_for,
    public_lede,
)
from foundry.spec import SiteSpec, fit

CATALOG_PATH = Path(__file__).resolve().parents[1] / "catalog" / "templates.json"

PAGES = (
    {"slug": "", "file": "index.html", "label": "Home", "index": True},
    {"slug": "work", "file": "work.html", "label": "Work", "index": True},
    {"slug": "about", "file": "about.html", "label": "About", "index": True},
    {"slug": "contact", "file": "contact.html", "label": "Contact", "index": True},
    {"slug": "privacy", "file": "privacy.html", "label": "Privacy", "index": True},
    {"slug": "terms", "file": "terms.html", "label": "Terms", "index": True},
    {"slug": "admin", "file": "admin/index.html", "label": "Inbox", "index": False},
)


def _channel(value: int) -> float:
    scaled = value / 255
    if scaled <= 0.04045:
        return scaled / 12.92
    return ((scaled + 0.055) / 1.055) ** 2.4


def _luminance(color: str) -> float:
    hex_color = color.lstrip("#")
    red = int(hex_color[0:2], 16)
    green = int(hex_color[2:4], 16)
    blue = int(hex_color[4:6], 16)
    return 0.2126 * _channel(red) + 0.7152 * _channel(green) + 0.0722 * _channel(blue)


def _contrast(fg: str, bg: str) -> float:
    left = _luminance(fg)
    right = _luminance(bg)
    lighter, darker = max(left, right), min(left, right)
    return (lighter + 0.05) / (darker + 0.05)


def _hex(color: str, fallback: str) -> str:
    if re.fullmatch(r"#[0-9A-Fa-f]{6}", color or ""):
        return color
    return fallback


def safe_palette(bg: str, accent: str, surface: str, scheme_hint: str = "") -> dict:
    """Keep catalog colors, and move text and button ink until the pairs pass WCAG AA."""
    bg = _hex(bg, "#0B0B10")
    accent = _hex(accent, "#E8C872")
    surface = _hex(surface, "#16161F")
    dark_text = "#F4F1E8"
    dark_muted = "#C8C2B4"
    light_text = "#0F172A"
    light_muted = "#334155"
    if _luminance(bg) > 0.45:
        text, muted, scheme = light_text, light_muted, "light"
        if _contrast(text, bg) < 4.5:
            bg = "#FFFFFF"
        if _contrast(muted, bg) < 4.5:
            muted = "#334155"
    else:
        text, muted, scheme = dark_text, dark_muted, "dark"
        if _contrast(text, bg) < 4.5:
            bg = "#0B0B10"
            text = dark_text
        if _contrast(muted, bg) < 4.5:
            muted = "#D6D0C4"
    ink = "#14120C" if _luminance(accent) > 0.35 else "#FFFFFF"
    if _contrast(ink, accent) < 4.5:
        ink = "#FFFFFF" if ink == "#14120C" else "#14120C"
    if _contrast(ink, accent) < 4.5:
        accent = "#E8C872"
        ink = "#1A1408"
    if _contrast(text, surface) < 4.5:
        surface = bg
    line = accent
    return {
        "bg": bg,
        "text": text,
        "muted": muted,
        "accent": accent,
        "accent_ink": ink,
        "card": surface,
        "line": line,
        "scheme": scheme_hint or scheme,
    }


def load_catalog() -> dict:
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def search_presets(query: str = "", category: str = "", limit: int = 24) -> dict:
    catalog = load_catalog()
    needle = query.strip().lower()
    items = []
    for entry in catalog["templates"]:
        if category and entry["category"] != category:
            continue
        haystack = " ".join([
            entry["id"],
            entry["title"],
            entry["description"],
            entry["categoryLabel"],
            entry["framework"],
        ]).lower()
        if needle and needle not in haystack:
            continue
        row = dict(entry)
        row["family"] = family_of(entry["category"])
        items.append(row)
    return {
        "count": catalog["count"],
        "matched": len(items),
        "templates": items[:limit],
    }


def get_preset(preset_id: str) -> dict | None:
    wanted = preset_id.strip().lower()
    for entry in load_catalog()["templates"]:
        if entry["id"].lower() == wanted:
            return entry
    return None


def _art_direction(family: str, bg: str, accent: str, surface: str, preset_id: str = "") -> dict:
    """A shared cyan shell does not keep its color. Each preset id picks its own palette."""
    dumped_shell = bg.lower() == DUMPED_SHELL[0] and surface.lower() == DUMPED_SHELL[1]
    if not dumped_shell:
        return safe_palette(bg, accent, surface)
    directed_bg, directed_accent, directed_surface = palette_for(family, preset_id)
    if accent.lower() not in DUMPED_ACCENTS:
        directed_accent = accent
    return safe_palette(directed_bg, directed_accent, directed_surface)


def _faqs(family: str, name: str) -> list[dict]:
    if family == "service":
        return [
            {
                "id": "how-to-request",
                "question": f"How do I ask {name} for a quote?",
                "answer": "Use the contact form and describe the job, the place, and the timing. The message is stored for the admin inbox, and the reply comes by email.",
            },
            {
                "id": "when-is-the-price",
                "question": "When is the price decided?",
                "answer": "After the scope is clear. This site does not publish a guessed price. The quote is written before any date is booked.",
            },
            {
                "id": "who-reads-messages",
                "question": "Who can read messages sent from this site?",
                "answer": "Only a signed-in Netlify Identity user with the admin role can open the inbox. The first confirmed account receives that role.",
            },
        ]
    if family == "course":
        return [
            {
                "id": "what-is-included",
                "question": f"What does {name} include?",
                "answer": "The work page lists the lessons or days in the order they are meant to be followed. The contact form is how you ask about access.",
            },
            {
                "id": "how-to-enroll",
                "question": "How do I enroll?",
                "answer": "Send your name, email, and the cohort or date you want through the contact form. Enrollment is confirmed by email, not by a charge on this page.",
            },
            {
                "id": "who-reads-messages",
                "question": "Who can read messages sent from this site?",
                "answer": "Only a signed-in Netlify Identity user with the admin role can open the inbox.",
            },
        ]
    return [
        {
            "id": "what-ships",
            "question": f"What does the {name} site ship with?",
            "answer": "A multi-page site, a contact form, a Netlify Function, a Blobs store, a Netlify Database migration for leads, and an Identity-gated inbox.",
        },
        {
            "id": "how-to-reach",
            "question": f"How do I reach {name}?",
            "answer": "Use the contact form. Your message is saved in Netlify Blobs and in the leads table when the database is provisioned.",
        },
        {
            "id": "who-reads-messages",
            "question": "Who can read messages sent from this site?",
            "answer": "Only a signed-in Netlify Identity user with the admin role can open the inbox. The first confirmed account receives that role.",
        },
    ]


def _offers(family: str, name: str, description: str) -> list[tuple[str, str, str]]:
    focus = focus_phrase(name)
    if family == "service":
        return [
            (focus, "On this site", f"{name} is hired for {focus}. The visit happens after the written quote."),
            ("The quote", "In writing", "Scope, timing, and price go in the reply before work starts."),
            ("The work", "As agreed", "The visit follows the quote. Changes get a new note."),
            ("The record", "In the inbox", "Every form message stays in the Netlify inbox for the admin."),
        ]
    if family == "studio":
        return [
            (focus, "On this site", f"{description}"),
            ("A new project", "By form", "Tell us the deadline, the pages, and the audience."),
            ("The build", "On Netlify", "The site deploys with functions, blobs, and the lead table."),
            ("The handoff", "Admin inbox", "You read new messages after signing in with the admin role."),
        ]
    if family == "course":
        return [
            (focus, "In order", f"{name} is laid out as a sequence about {focus}, not a pile of links."),
            ("The lesson", "On the work page", "Each block says what you do and what you should be able to do next."),
            ("Access", "By email", "Ask through the form. Access is confirmed in the reply."),
            ("Questions", "The inbox", "The instructor reads the form from the admin inbox."),
        ]
    if family == "game":
        return [
            (focus, "On this page", f"{name} explains the rules and the goal for {focus}."),
            ("A session", "In the browser", "The page loads without an account."),
            ("Feedback", "The form", "Bugs and ideas go to the admin inbox."),
            ("The record", "Stored", "Messages land in Blobs and in the leads table."),
        ]
    if family == "web3":
        return [
            (focus, "Explained here", f"{description}"),
            ("No seed phrase", "Ever", "This form does not ask for a seed phrase or a private key."),
            ("A question", "By email", "Ask through the contact form and wait for the reply."),
            ("The record", "Admin only", "Only an admin can read what was sent."),
        ]
    return [
        (focus, "Named here", description),
        ("The pages", "Indexed", "Home, work, about, contact, privacy, and terms each have a canonical URL."),
        ("The form", "Delivered", "Messages go through a Netlify Function into Blobs and the database."),
        ("The inbox", "Admin role", "The inbox stays behind the admin login. The first account is the admin."),
    ]


def _plans(family: str) -> list[dict]:
    if family == "service":
        return [
            {"name": "First look", "detail": "We read the form, ask what is missing, and say whether the job is a fit."},
            {"name": "Written quote", "detail": "The price and the scope are in the reply. Nothing is booked before that."},
            {"name": "The job", "detail": "Work follows the quote. A change in scope gets a new written line."},
        ]
    if family == "course":
        return [
            {"name": "Follow along", "detail": "Use the work page in order. No seat is reserved until you write."},
            {"name": "A seat", "detail": "Ask for a cohort through the form. The reply confirms the date and the cost."},
            {"name": "A group", "detail": "A team can ask for several seats. The invoice, if any, is sent by email."},
        ]
    return [
        {"name": "Studio", "detail": "The public site, the contact form, and the Netlify function that stores each message."},
        {"name": "Team", "detail": "More than one Identity user. Only accounts with the admin role can open the inbox."},
        {"name": "Operator", "detail": "The same inbox, with the leads table applied by the Netlify Database migration on deploy."},
    ]


def lock_brief(spec: SiteSpec) -> dict:
    """Resolve the preset first. Compilation uses this object and does not invent a second plan later."""
    if spec.preset:
        entry = get_preset(spec.preset)
        if entry is None:
            raise ValueError(
                f"Unknown preset '{spec.preset}'. Search the studio catalog and choose a preset before compiling."
            )
        family = family_of(entry["category"])
        name = spec.name if spec.name and spec.name != "Sovereign Site" else entry["title"]
        custom = " ".join(spec.description.split())
        if len(custom) >= 50 and not is_boilerplate(custom, name):
            lede = fit(custom, 155)
        elif not is_boilerplate(entry["description"], name):
            lede = fit(entry["description"], 155)
        else:
            lede = fit(public_lede(family, name), 155)
        faqs = _faqs(family, name)
        return {
            "id": entry["id"],
            "source": "catalog",
            "family": family,
            "name": name,
            "category": entry["categoryLabel"],
            "framework_hint": entry["framework"],
            "headline": headline(family, name, entry["id"]),
            "lede": lede,
            "colors": _art_direction(family, entry["bg"], entry["accent"], entry["surface"], entry["id"]),
            "motif": motif_of(entry["id"]),
            "mark": focus_phrase(name),
            "cards": _offers(family, name, lede),
            "faqs": faqs,
            "plans": _plans(family),
            "pages": PAGES,
        }

    archetype = spec.archetype
    faqs = [
        {"id": item[0], "question": item[1], "answer": item[2]}
        for item in archetype["faqs"]
    ]
    return {
        "id": spec.template,
        "source": "archetype",
        "family": "software",
        "name": spec.name,
        "category": archetype["category"],
        "framework_hint": spec.stack,
        "headline": spec.headline,
        "lede": spec.lede,
        "colors": dict(spec.colors),
        "motif": motif_of(spec.template),
        "mark": focus_phrase(spec.name),
        "cards": list(archetype["cards"]),
        "faqs": faqs,
        "plans": _plans("software"),
        "pages": PAGES,
    }
