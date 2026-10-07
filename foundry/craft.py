"""Family craft for generated sites.

The studio skill `.cursor/skills/zoth-webgen-craft/SKILL.md` describes these rules.
Change the copy and palettes here, then keep the audit at 100.
"""

from __future__ import annotations

FAMILIES = ("service", "studio", "course", "game", "web3", "software")

FAMILY_PALETTES = {
    "service": ("#f4f0e6", "#0f6b4c", "#fffdf8"),
    "studio": ("#14110f", "#e8a598", "#221c18"),
    "course": ("#f7f1e6", "#1e3a8a", "#fffaf2"),
    "game": ("#07060d", "#ff4d8d", "#161022"),
    "web3": ("#070711", "#c084fc", "#140e22"),
    "software": ("#0c1016", "#9ec5ff", "#171d28"),
}
DUMPED_SHELL = ("#050711", "#0c1122")
DUMPED_ACCENTS = {"#00f0ff", "#38bdf8"}
MOTIFS = ("poster", "stripe", "band", "quiet", "frame", "dense", "split", "stack")
LIGHT_WHEEL = (
    ("#f4f0e6", "#0f6b4c", "#fffdf8"),
    ("#f7f3ea", "#9a3412", "#fffaf3"),
    ("#f3f6fb", "#1d4ed8", "#f8fbff"),
    ("#f6f1ea", "#6d28d9", "#fbf8ff"),
    ("#f4f7f2", "#3f6212", "#f8fbf4"),
    ("#f8f1f2", "#9f1239", "#fff7f8"),
    ("#f3f4f6", "#0f172a", "#f8fafc"),
    ("#f7f4ef", "#b45309", "#fffbf5"),
    ("#eef6f6", "#0f766e", "#f4fbfb"),
    ("#f5f0fa", "#5b21b6", "#faf7ff"),
    ("#f6f3ee", "#44403c", "#faf8f5"),
    ("#eef2ff", "#3730a3", "#f5f7ff"),
)
DARK_WHEEL = (
    ("#14110f", "#e8a598", "#221c18"),
    ("#07060d", "#ff4d8d", "#161022"),
    ("#0c1016", "#9ec5ff", "#171d28"),
    ("#10140c", "#bef264", "#1a2212"),
    ("#140c0c", "#fb7185", "#241416"),
    ("#0c1214", "#5eead4", "#142024"),
    ("#12100a", "#fbbf24", "#221c10"),
    ("#0e1018", "#a5b4fc", "#171a28"),
    ("#101010", "#f4f1e8", "#1c1c1c"),
    ("#0c1410", "#6ee7b7", "#14201a"),
    ("#160e14", "#f0abfc", "#241822"),
    ("#0a1018", "#7dd3fc", "#121c28"),
)
_FOCUS_SKIP = {
    "the", "and", "app", "website", "site", "web", "with", "for", "of", "in",
    "a", "an", "to", "on", "days", "day",
}


def stamp(preset_id: str) -> int:
    return sum((index + 1) * ord(char) for index, char in enumerate(preset_id or "preset"))


def motif_of(preset_id: str) -> str:
    return MOTIFS[(stamp(preset_id) // 3) % len(MOTIFS)]


def palette_for(family: str, preset_id: str) -> tuple[str, str, str]:
    wheel = LIGHT_WHEEL if family in {"service", "course"} else DARK_WHEEL
    return wheel[stamp(preset_id) % len(wheel)]


def focus_phrase(name: str) -> str:
    words = []
    for word in (name or "").replace("-", " ").split():
        token = "".join(char for char in word if char.isalnum())
        if len(token) < 3 or token.lower() in _FOCUS_SKIP:
            continue
        words.append(token)
    if len(words) >= 2:
        return f"{words[-2]} {words[-1]}"
    if words:
        return words[-1]
    return name or "This site"


def family_of(category: str) -> str:
    if category == "01-clients-services":
        return "service"
    if category in {"05-portfolio-agency", "13-creative-media"}:
        return "studio"
    if category == "06-learning-courses":
        return "course"
    if category == "09-games-experiments":
        return "game"
    if category == "08-crypto-web3":
        return "web3"
    return "software"


def is_boilerplate(text: str, name: str) -> bool:
    low = " ".join((text or "").lower().split())
    if len(low) < 50:
        return True
    if low == name.strip().lower():
        return True
    return low.startswith((
        "rebrand and deploy",
        "high-performance",
        "getting started with",
        "react + typescript + vite",
    )) or "starter app" in low or "create react app" in low


def public_lede(family: str, name: str) -> str:
    lines = {
        "service": f"{name} looks at the job, writes the scope and the price, and books the date only after that reply.",
        "studio": f"{name} shows the work on this site. A new project starts when you write, and the reply confirms the scope.",
        "course": f"{name} is a sequence you follow in order. Ask for a seat through the form, and the reply confirms access.",
        "game": f"{name} states the goal and the rules here. You can start without an account, and notes go through the form.",
        "web3": f"{name} explains the project in public. The form never asks for a seed phrase, a key, or a payment card.",
        "software": f"{name} is a multi-page site with a contact form. Messages wait in an inbox that only an admin can open.",
    }
    return lines.get(family, lines["software"])


def headline(family: str, name: str, preset_id: str = "") -> str:
    variant = stamp(preset_id) % 3 if preset_id else 0
    lines = {
        "service": [
            f"{name} writes the quote before the work is booked",
            f"{name} writes the price after the form",
            f"A date with {name} waits for the written reply",
        ],
        "studio": [
            f"{name} publishes the work and takes the next project by form",
            f"{name} shows the work here and starts the next one from the form",
            f"Write {name}. The reply confirms the scope",
        ],
        "course": [
            f"{name} is a path you follow, then ask to join",
            f"{name} is a sequence. Ask for a seat by form",
            f"Follow {name} in order. A seat is confirmed by email",
        ],
        "game": [
            f"{name} tells you the goal before you start",
            f"{name} states the goal on this page and does not ask you to sign in",
            f"Read the goal, then send {name} a note through the form",
        ],
        "web3": [
            f"{name} explains the project without asking for a key",
            f"{name} is explained in public and never asks for a seed phrase",
            f"Read this page. Do not send {name} a key or a payment card",
        ],
        "software": [
            f"{name} is ready to deploy, and the inbox stays behind the admin login",
            f"{name} ships with a form, and the inbox stays behind the admin login",
            f"{name} keeps the inbox behind the admin login",
        ],
    }
    choices = lines.get(family, lines["software"])
    return choices[variant]


def policy(kind: str, name: str) -> list[tuple[str, str]]:
    if kind == "privacy":
        return [
            ("What you type", "Name, email, an optional phone number, and the message."),
            ("Where it is kept", f"Netlify Blobs, in the store named leads, and in the leads table for {name} when the database is on."),
            ("Who can open it", "An account with the admin role. The first confirmed account receives that role."),
            ("What is not collected", "This site does not run a third-party analytics tag, and it does not sell the form contents."),
            ("A copy or a deletion", "Ask through the same contact form."),
        ]
    return [
        ("A request", f"Sending the form asks {name} for a reply. It is not a contract."),
        ("A price", "Scope and price are written in the reply. Nothing is booked before that."),
        ("A payment", "The form does not take a card, a wallet, or a seed phrase."),
        ("What to leave out", "Do not send passwords, seed phrases, or card numbers. Those values are not requested."),
    ]


def cta(family: str) -> str:
    labels = {
        "service": "Request a quote",
        "studio": "Start a project",
        "course": "Ask for a seat",
        "game": "Send a note",
        "web3": "Ask a question",
        "software": "Open the form",
    }
    return labels.get(family, labels["software"])


def facts(family: str) -> list[tuple[str, str]]:
    table = {
        "service": [("Quote", "Written after the form"), ("Date", "Booked after the reply"), ("Form", "No payment card")],
        "studio": [("Work", "Published on this site"), ("Scope", "Confirmed in the reply"), ("Form", "Starts the project")],
        "course": [("Order", "Listed on the work page"), ("Seat", "Confirmed by email"), ("Charge", "Not taken here")],
        "game": [("Account", "Not required"), ("Goal", "Stated on this page"), ("Notes", "Through the form")],
        "web3": [("Keys", "Never requested"), ("Reply", "Comes by email"), ("Inbox", "Admin only")],
        "software": [("6", "Public pages"), ("Form", "Netlify Function"), ("Inbox", "Admin role")],
    }
    return table.get(family, table["software"])


def section_titles(family: str) -> tuple[str, str, str]:
    table = {
        "service": ("The work", "How a job is booked", "Questions"),
        "studio": ("On this site", "How a project starts", "Questions"),
        "course": ("The path", "How you join", "Questions"),
        "game": ("How it plays", "How a session starts", "Questions"),
        "web3": ("What is public", "How to ask", "Questions"),
        "software": ("What ships", "How access works", "Questions"),
    }
    return table.get(family, table["software"])


def surface() -> list[tuple[str, str]]:
    """The deploy that every stack actually writes. Do not invent a second list in markup."""
    return [
        ("Home", "The public introduction"),
        ("Work", "The sequence on its own page"),
        ("About", "Who the site is for"),
        ("Contact", "The form, with a honeypot"),
        ("Privacy", "What the form stores"),
        ("Terms", "A message is not a payment"),
        ("Function", "Netlify Function receives the form"),
        ("Blobs", "Store name is leads"),
        ("Database", "Table leads, created on deploy"),
        ("Identity", "The admin role opens the inbox"),
        ("Search", "Sitemap, robots, and llms.txt"),
        ("Agents", "WebMCP plus a local MCP server"),
    ]


def layout(family: str) -> str:
    """Rail families put the plate under the lede. Ticket families keep it beside the lede."""
    if family in {"course", "software"}:
        return "rail"
    return "ticket"


def marquee(family: str, name: str = "") -> list[str]:
    table = {
        "service": ["The visit", "The quote", "The work", "The record"],
        "studio": ["Selected work", "A new project", "The build", "The handoff"],
        "course": ["The path", "The lesson", "A seat", "The reply"],
        "game": ["The goal", "No account", "A session", "A note"],
        "web3": ["Public project", "No seed phrase", "A question", "Admin inbox"],
        "software": ["Public pages", "The form", "The leads table", "Admin inbox"],
    }
    items = list(table.get(family, table["software"]))
    phrase = focus_phrase(name) if name else ""
    if phrase and phrase not in items:
        items = [phrase, *items[:-1]]
    return items


def work_heading(family: str) -> str:
    table = {
        "service": "How a job runs",
        "studio": "Selected work",
        "course": "The path",
        "game": "How a session goes",
        "web3": "What stays public",
        "software": "What ships",
    }
    return table.get(family, table["software"])


def work_intro(family: str, name: str) -> str:
    table = {
        "service": f"{name} lists the visit, the written quote, the work, and the record. The price is not on this page.",
        "studio": f"{name} shows what is published here. A new project starts when you write, and the reply confirms the scope.",
        "course": f"{name} is meant to be followed in order. A seat is confirmed by email, and this page does not take a charge.",
        "game": f"{name} states the goal before a session starts. No account is required, and notes go through the form.",
        "web3": f"{name} keeps the explanation public. The form never asks for a seed phrase, a private key, or a payment card.",
        "software": f"{name} ships six public pages, a contact function, and an inbox that only an admin can open.",
    }
    return table.get(family, table["software"])


def contact_intro(family: str, name: str) -> str:
    table = {
        "service": f"Tell {name} the place, the timing, and the job. The quote comes back by email. This form does not take a payment card.",
        "studio": f"Tell {name} the pages, the audience, and the date. The reply confirms the scope. This form does not take a payment card.",
        "course": f"Ask {name} for a seat. Include the cohort or the date you want. Nothing is charged on this page.",
        "game": f"Send {name} a bug or an idea. No account, password, or seed phrase is required.",
        "web3": f"Ask {name} a question in writing. Do not send a seed phrase, a private key, or a payment card.",
        "software": f"Write {name}. The message is stored for the admin inbox, and the reply comes by email.",
    }
    return table.get(family, table["software"])


def about_blocks(family: str, name: str, preset_id: str) -> list[tuple[str, str]]:
    locked = (
        "Locked before write",
        f"This site was compiled from the preset {preset_id}. The pages, the form, and the Netlify services were chosen before the files were written.",
    )
    stored = (
        "Where a message goes",
        f"A message to {name} goes through a Netlify Function into a Blobs store named leads, and into the leads table when the database is on. Only an admin can open the inbox.",
    )
    third = {
        "service": ("The quote", "Scope and price are written in the reply. A date is not booked before that."),
        "studio": ("The next project", "The form is how a project starts. The reply is the scope, not a charge on this page."),
        "course": ("The path", "The work page is the order. A seat is confirmed by email."),
        "game": ("The session", "The page states the goal. You can start without an account."),
        "web3": ("No key", "This site explains the project. It does not ask for a seed phrase or a private key."),
        "software": ("The deploy", "The same pages, function, and inbox ship on HTML, Astro, React, and React with MUI."),
    }
    return [locked, stored, third.get(family, third["software"])]


def next_steps(family: str) -> list[tuple[str, str]]:
    table = {
        "service": [
            ("The inbox", "The form is stored for the admin."),
            ("The reply", "Scope and price come back by email."),
            ("The date", "Nothing is booked before that reply."),
        ],
        "studio": [
            ("The brief", "Pages, audience, and the date you need."),
            ("The reply", "The scope is confirmed in writing."),
            ("The build", "Work starts after that reply, not before."),
        ],
        "course": [
            ("The request", "Name the cohort or the date you want."),
            ("The reply", "Access is confirmed by email."),
            ("The charge", "Nothing is charged on this page."),
        ],
        "game": [
            ("The note", "Bugs and ideas go to the inbox."),
            ("The account", "You do not need one to write."),
            ("The key", "A password is not requested."),
        ],
        "web3": [
            ("The question", "Ask in writing and wait for email."),
            ("The key", "A seed phrase is never requested."),
            ("The inbox", "Only an admin can read what you sent."),
        ],
        "software": [
            ("The function", "The form posts to a Netlify Function."),
            ("The store", "The message is kept for the leads inbox."),
            ("The reply", "An admin reads it and answers by email."),
        ],
    }
    return table.get(family, table["software"])


def extra_fields(family: str) -> list[tuple[str, str, str]]:
    if family == "service":
        return [
            ("place", "Where is the job?", "street-address"),
            ("timing", "When do you need it?", "off"),
        ]
    if family == "studio":
        return [("deadline", "When do you need it?", "off")]
    if family == "course":
        return [("seat_date", "Which date do you want?", "off")]
    return []


def caution(family: str) -> str:
    if family == "web3":
        return "Do not send a seed phrase, a private key, or a payment card."
    if family == "game":
        return "You can start without an account. The form does not ask for a password."
    return ""


def plate_label(family: str) -> str:
    labels = {
        "service": "Job ticket",
        "studio": "Project plate",
        "course": "Syllabus",
        "game": "Rules card",
        "web3": "Public note",
        "software": "Ship list",
    }
    return labels.get(family, labels["software"])


def plate_items(family: str, name: str) -> list[tuple[str, str, str]]:
    if family == "service":
        return [
            ("Place", "You write it", "The form asks where the job is."),
            ("Timing", "You write it", "The form asks when you need the work."),
            ("Scope", "In the reply", f"{name} writes what is included before a date is booked."),
            ("Price", "In the reply", "This page does not publish a price."),
        ]
    if family == "studio":
        return [
            ("The brief", "You write it", "Pages, audience, and the date you need it."),
            ("The scope", "In the reply", f"{name} confirms what the project includes."),
            ("The build", "On Netlify", "Functions, blobs, and the leads table ship with the site."),
            ("The inbox", "Admin role", "New messages open only after an admin signs in."),
        ]
    if family == "course":
        return [
            ("Order", "Work page", "Follow the lessons in the order they are listed."),
            ("A seat", "By email", "Ask through the form. Nothing is charged on this page."),
            ("Access", "In the reply", "The reply confirms the date and how you get in."),
            ("A group", "Same form", "A team can ask for more than one seat."),
        ]
    if family == "game":
        return [
            ("Goal", "On this page", f"{name} states what you are trying to do."),
            ("Start", "No account", "The page loads without a sign-in."),
            ("A note", "The form", "Bugs and ideas go to the admin inbox."),
            ("A key", "Not requested", "The form does not ask for a password or a seed phrase."),
        ]
    if family == "web3":
        return [
            ("The project", "On this page", f"{name} explains what is public."),
            ("A question", "The form", "Ask in writing and wait for the email reply."),
            ("A seed phrase", "Never", "Do not send a seed phrase or a private key."),
            ("The inbox", "Admin role", "Only an admin can read what was sent."),
        ]
    return [
        ("Pages", "Indexed", "Home, work, about, contact, privacy, and terms."),
        ("The form", "A function", "Messages go through a Netlify Function."),
        ("Storage", "Blobs and SQL", "Each message is stored for the leads table."),
        ("The inbox", "Admin role", "The first confirmed account is the admin."),
    ]
