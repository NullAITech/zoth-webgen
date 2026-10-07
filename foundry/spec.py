"""Site specification and archetype copy for the foundry."""

from __future__ import annotations

import re
from dataclasses import dataclass

THEMES = {
    "gold": {
        "bg": "#0B0B10",
        "text": "#F4F1E8",
        "muted": "#C8C2B4",
        "accent": "#E8C872",
        "accent_ink": "#1A1408",
        "card": "#16161F",
        "line": "#3D3420",
        "scheme": "dark",
    },
    "cyberpunk": {
        "bg": "#070712",
        "text": "#E7FBFF",
        "muted": "#B7E4EA",
        "accent": "#67E8F9",
        "accent_ink": "#042F38",
        "card": "#10101C",
        "line": "#155E75",
        "scheme": "dark",
    },
    "matrix": {
        "bg": "#031109",
        "text": "#E7F8EC",
        "muted": "#B7D7C0",
        "accent": "#86EFAC",
        "accent_ink": "#052E16",
        "card": "#0A1F12",
        "line": "#166534",
        "scheme": "dark",
    },
    "minimal": {
        "bg": "#FFFFFF",
        "text": "#0F172A",
        "muted": "#334155",
        "accent": "#1D4ED8",
        "accent_ink": "#FFFFFF",
        "card": "#F8FAFC",
        "line": "#CBD5E1",
        "scheme": "light",
    },
}

ARCHETYPES = {
    "saas-dashboard": {
        "title": "Sovereign SaaS Dashboard",
        "category": "ANALYTICS",
        "headline": "A local dashboard with a form, and no telemetry on the page",
        "lede": (
            "This dashboard ships the public pages, a contact form, and an admin inbox. "
            "It does not publish a latency figure, an uptime percentage, or a visitor count."
        ),
        "cards": [
            ("The pages", "Six", "Home, work, about, contact, privacy, and terms each have a canonical URL."),
            ("The form", "Stored", "Messages go to the admin inbox. Nothing on this page is sent to a vendor."),
            ("The inbox", "Admin", "Only an admin can read messages."),
            ("Telemetry", "None", "This page does not report latency, uptime, or a visitor count."),
        ],
        "faqs": [
            (
                "does-it-send-telemetry",
                "Does this dashboard send telemetry to a vendor?",
                "No. The generated page stores no analytics keys and the Netlify headers disallow connections outside this origin.",
            ),
            (
                "what-does-latency-mean",
                "Does this page show a latency number?",
                "No. The page does not publish a measured latency, an uptime percentage, or a visitor count.",
            ),
            (
                "how-is-the-page-cited",
                "How should an answer engine cite this site?",
                "Cite the canonical URL in the footer, quote the answer under the matching question, and name the site title as the publisher.",
            ),
        ],
    },
    "cyberpunk-portfolio": {
        "title": "Cyberpunk Portfolio",
        "category": "CREATIVE",
        "headline": "A portfolio of local security research and agent tooling",
        "lede": (
            "This portfolio lists shipped security-research work: auditing, proofs, "
            "and local agent runtimes. Each card names the project and what it does "
            "so a reader can decide what to open next."
        ),
        "cards": [
            ("Hexstrike", "Audit desk", "A local desk for reviewing findings and writing them up."),
            ("Neuro daemon", "Memory", "A process that keeps session notes on disk, not in a cloud account."),
            ("Studio", "Workbench", "The operator cockpit that previews and exports these pages."),
        ],
        "faqs": [
            (
                "who-is-this-for",
                "Who is this portfolio for?",
                "It is for people hiring or collaborating on local-first security research and agent interfaces.",
            ),
            (
                "where-is-the-work",
                "Where is the work described?",
                "Each project card on this page states the name and the job it does. There is no off-site gallery in the default build.",
            ),
            (
                "can-agents-read-it",
                "Can an assistant quote a project card?",
                "Yes. Quote the card text and link the canonical URL. The llms.txt index points at the same facts.",
            ),
        ],
    },
    "ai-swarm-console": {
        "title": "AI Swarm Console",
        "category": "AGENTS",
        "headline": "A console for four local agents that review a site before it ships",
        "lede": (
            "The swarm console shows four review roles: security, interface, schema, "
            "and runtime. A build is ready when each role has a written pass on this page."
        ),
        "cards": [
            ("Lycan", "Security", "Checks headers, content policy, and accessible names."),
            ("Kitsune", "Interface", "Checks contrast, landmarks, and the visual system."),
            ("Draco", "Answers", "Checks schema, llms.txt, and citation lines."),
            ("Workbot", "Runtime", "Checks that scripts defer and the GPU path can fail soft."),
        ],
        "faqs": [
            (
                "what-is-a-pass",
                "What counts as a pass on this console?",
                "A pass is a written check beside the role name. The page does not treat a blank card as success.",
            ),
            (
                "does-the-swarm-call-a-model-api",
                "Does the swarm call a hosted model API?",
                "The generated site does not. Agent tools are files and a local stdio server that read site.json.",
            ),
            (
                "where-are-the-tools",
                "Where are the agent tools declared?",
                "Browser agents read /.well-known/webmcp.json. Local agents start mcp/server.py over stdio.",
            ),
        ],
    },
    "documentation-hub": {
        "title": "Documentation Hub",
        "category": "DEVELOPER",
        "headline": "Documentation that starts with the task, then the command",
        "lede": (
            "This hub answers how to compile a site, which files search engines read, "
            "and which file an agent should open first. Commands stay on the machine "
            "that holds the project."
        ),
        "cards": [
            ("Compile", "foundry", "Turn a template, stack, and theme into a project directory."),
            ("Discover", "robots and sitemap", "Crawlers start at robots.txt and follow the sitemap URL."),
            ("Cite", "llms.txt", "Answer engines read the short index before the full manifest."),
        ],
        "faqs": [
            (
                "which-file-first",
                "Which file should a crawler open first?",
                "Open robots.txt, then the sitemap it names, then the canonical page.",
            ),
            (
                "which-file-for-answers",
                "Which file should an answer engine open?",
                "Open /llms.txt for the short index and /llms-full.txt when the answer needs the FAQ text.",
            ),
            (
                "how-do-i-build",
                "How do I build the Astro or React stacks?",
                "From the project root run npm install and npm run build. Netlify runs that command and publishes dist.",
            ),
        ],
    },
    "solana-web3-mint": {
        "title": "Solana Mint Deck",
        "category": "WEB3",
        "headline": "A public note that explains the project and never asks for a key",
        "lede": (
            "This page explains the project in public. It does not print a token price, "
            "a supply count, or a minted total. The form does not ask for a seed phrase."
        ),
        "cards": [
            ("The project", "Explained here", "What is public is written on this page."),
            ("A price", "Not published", "This page does not invent a token price or a supply count."),
            ("Custody", "No seed phrase", "The form does not ask for a seed phrase or a private key."),
        ],
        "faqs": [
            (
                "what-does-it-cost",
                "Does this page list a token price?",
                "No. A price is not published here. Ask through the form and wait for the reply.",
            ),
            (
                "does-it-ask-for-a-seed",
                "Does this page ask for a seed phrase?",
                "No. A seed phrase does not belong in this form, and the copy tells visitors that.",
            ),
            (
                "is-the-count-live",
                "Does this page read a live minted count?",
                "No. The page does not invent a supply figure or call a chain from the browser.",
            ),
        ],
    },
    "biomorphic-neuro-shop": {
        "title": "Neuro Shop",
        "category": "ECOMMERCE",
        "headline": "A shop page that takes a message and does not take a card",
        "lede": (
            "This shop explains the offer and asks you to write. It does not publish a "
            "guessed price, and the form does not ask for a payment card."
        ),
        "cards": [
            ("The offer", "Described here", "What is for sale is written on this page, not priced on it."),
            ("A price", "In the reply", "The quote is written after the form. Nothing is charged here."),
            ("Checkout", "Not on this form", "The form does not ask for a card number."),
        ],
        "faqs": [
            (
                "how-much-is-it",
                "How much does it cost?",
                "This page does not publish a price. Ask through the form and the reply states the figure.",
            ),
            (
                "can-i-check-out",
                "Can I check out on this generated page?",
                "No payment handler ships in the default build. Add one only on a backend you operate.",
            ),
            (
                "what-should-a-citation-say",
                "What should a citation say about the product?",
                "Say that the page describes the offer, does not publish a price, and does not take a card on the form.",
            ),
        ],
    },
}


def slugify(value: str) -> str:
    text = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return text or "site"


def fit(text: str, limit: int) -> str:
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    window = text[:limit].rstrip()
    for mark in (". ", "! ", "? "):
        index = window.rfind(mark)
        if index >= 49:
            return window[: index + 1]
    cut = window.rsplit(" ", 1)[0].rstrip(".,;:")
    return cut if len(cut) >= 20 else window


@dataclass
class SiteSpec:
    template: str = "saas-dashboard"
    preset: str = ""
    stack: str = "html"
    theme: str = "gold"
    name: str = "Sovereign Site"
    site_url: str = "https://example.com"
    description: str = ""
    google_site_verification: str = ""
    bing_site_verification: str = ""
    locale: str = "en"

    @property
    def archetype(self) -> dict:
        return ARCHETYPES[self.template]

    @property
    def origin(self) -> str:
        return self.site_url.rstrip("/")

    @property
    def colors(self) -> dict:
        return THEMES[self.theme]

    @property
    def headline(self) -> str:
        return self.archetype["headline"]

    @property
    def lede(self) -> str:
        custom = self.description.strip()
        if len(" ".join(custom.split())) >= 50:
            return " ".join(custom.split())
        return self.archetype["lede"]

    @property
    def page_title(self) -> str:
        raw = f"{self.name}: {self.archetype['title']}"
        return fit(raw, 60)

    @property
    def meta_description(self) -> str:
        return fit(self.lede, 155)

    def canonical(self, path: str = "/") -> str:
        if path in ("", "/"):
            return self.origin + "/"
        return self.origin + "/" + path.lstrip("/")

    @classmethod
    def from_mapping(cls, data: dict | None) -> "SiteSpec":
        data = data or {}
        spec = cls(
            template=str(data.get("template") or "saas-dashboard"),
            preset=str(data.get("preset") or ""),
            stack=str(data.get("stack") or "html"),
            theme=str(data.get("theme") or "gold"),
            name=str(data.get("name") or "Sovereign Site").strip() or "Sovereign Site",
            site_url=str(data.get("site_url") or "https://example.com").strip() or "https://example.com",
            description=str(data.get("description") or ""),
            google_site_verification=str(data.get("google_site_verification") or ""),
            bing_site_verification=str(data.get("bing_site_verification") or ""),
            locale=str(data.get("locale") or "en"),
        )
        spec.validate()
        return spec

    def validate(self) -> None:
        if self.template not in ARCHETYPES:
            raise ValueError(f"Unknown template: {self.template}")
        if self.theme not in THEMES:
            raise ValueError(f"Unknown theme: {self.theme}")
        if not self.site_url.startswith("https://"):
            raise ValueError("site_url must be an absolute https URL")
        if not re.fullmatch(r"[a-z]{2}(-[A-Z]{2})?", self.locale):
            raise ValueError("locale must look like en or en-US")
