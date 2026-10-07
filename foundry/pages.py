"""Multi-page documents. The brief is already locked when these run."""

from __future__ import annotations

from foundry.craft import about_blocks, contact_intro, cta, extra_fields, facts, next_steps, policy, work_heading, work_intro
from foundry.markup import chrome, closer_html, document, esc, soft_wrap
from foundry.spec import SiteSpec, fit


def _name(spec: SiteSpec) -> str:
    return spec.brief["name"]


def _ledger(spec: SiteSpec) -> str:
    rows = []
    for index, (title, metric, copy) in enumerate(spec.brief["cards"], start=1):
        rows.append(
            "<li>"
            f"<span>{index:02d}</span>"
            "<div>"
            f"<h2>{esc(title)}</h2>"
            f"<p class=\"metric\">{esc(metric)}</p>"
            f"<p>{esc(copy)}</p>"
            "</div>"
            "</li>"
        )
    return f'<ol class="ledger">{"".join(rows)}</ol>'


def _cards(spec: SiteSpec) -> str:
    blocks = []
    for title, metric, copy in spec.brief["cards"]:
        blocks.append(
            "<article class=\"card magic-card\">"
            f"<h2>{esc(title)}</h2><p class=\"metric\">{esc(metric)}</p><p>{esc(copy)}</p>"
            "</article>"
        )
    return "".join(blocks)


def _steps(spec: SiteSpec) -> str:
    rows = []
    for index, (title, copy) in enumerate(next_steps(spec.brief.get("family") or "software"), start=1):
        rows.append(
            f"<li><span>{index:02d}</span><div><strong>{esc(title)}</strong><p>{esc(copy)}</p></div></li>"
        )
    return f'<ol class="steps">{"".join(rows)}</ol>'


def _facts(spec: SiteSpec) -> str:
    items = "".join(
        f"<li><strong>{esc(value)}</strong><span>{esc(note)}</span></li>"
        for value, note in facts(spec.brief.get("family") or "software")
    )
    return f'<ul class="facts">{items}</ul>'


def _policy(kind: str, name: str) -> str:
    rows = "".join(
        f"<li><strong>{esc(title)}</strong><p>{esc(copy)}</p></li>"
        for title, copy in policy(kind, name)
    )
    return f'<ul class="policy">{rows}</ul>'


def _head(kicker: str, title_html: str) -> str:
    return (
        '<div class="section-head">'
        f'<p class="kicker">{esc(kicker)}</p>'
        f'<h1 class="shine">{title_html}</h1>'
        "</div>"
    )


def contact_fields(spec: SiteSpec) -> str:
    extras = "".join(
        f'<label for="{key}">{esc(label)}</label>\n'
        f'<input id="{key}" name="{key}" type="text" autocomplete="{autocomplete}">\n'
        for key, label, autocomplete in extra_fields(spec.brief.get("family") or "software")
    )
    return f"""<form id="contact-form" class="contact" action="/.netlify/functions/contact" method="post">
      <p id="form-status" hidden>Message received. A reply will come by email.</p>
      <div class="honeypot">
        <label for="company_website">Company website</label>
        <input id="company_website" name="company_website" type="text" tabindex="-1" autocomplete="off">
      </div>
      <input type="hidden" name="page" value="/contact">
      <label for="name">Name</label>
      <input id="name" name="name" type="text" autocomplete="name" required minlength="2">
      <label for="email">Email</label>
      <input id="email" name="email" type="email" autocomplete="email" required>
      <label for="phone">Phone, if you want a call back</label>
      <input id="phone" name="phone" type="tel" autocomplete="tel">
      {extras}<label for="message">What should {_name(spec)} know?</label>
      <textarea id="message" name="message" required minlength="10"></textarea>
      <button type="submit">{esc(cta(spec.brief.get("family") or "software"))}</button>
    </form>"""


def _about(spec: SiteSpec) -> str:
    blocks = []
    for title, copy in about_blocks(spec.brief.get("family") or "software", _name(spec), spec.brief["id"]):
        blocks.append(
            "<article class=\"card magic-card\">"
            f"<h2>{esc(title)}</h2><p>{esc(copy)}</p>"
            "</article>"
        )
    return "".join(blocks)


def render_pages(spec: SiteSpec) -> dict[str, str]:
    name = _name(spec)
    family = spec.brief.get("family") or "software"
    pages = {
        "index.html": document(spec),
        "work.html": document(
            spec,
            chrome(spec, f"""<section class="section wrap page-hero">
      {_head("Work", esc(work_heading(family)))}
      <p class="lede">{esc(work_intro(family, name))}</p>
      {_facts(spec)}
      {_ledger(spec)}
    </section>{closer_html(spec)}""", path="/work"),
            path="/work",
            title=fit(f"Work from {name}", 60),
            description=fit(f"What {name} publishes, how a job is scoped, and where a message goes after you send it.", 155),
        ),
        "about.html": document(
            spec,
            chrome(spec, f"""<section class="section wrap page-hero">
      {_head("About", "About " + soft_wrap(name))}
      <p class="lede">{esc(spec.brief["lede"])}</p>
      <div class="grid">
        {_about(spec)}
      </div>
    </section>{closer_html(spec)}""", path="/about"),
            path="/about",
            title=fit(f"About {name}", 60),
            description=fit(f"{name} explains who the site is for, how a message is stored, and who can read the inbox.", 155),
        ),
        "contact.html": document(
            spec,
            chrome(spec, f"""<section class="section wrap page-hero">
      <div class="split">
        <div>
          {_head("Contact", "Contact " + soft_wrap(name))}
          <p class="lede">{esc(contact_intro(family, name))}</p>
          <p class="kicker">After you send</p>
          {_steps(spec)}
        </div>
        <div class="panel">{contact_fields(spec)}</div>
      </div>
    </section>""", path="/contact"),
            path="/contact",
            title=fit(f"Contact {name}", 60),
            description=fit(f"Write to {name}. The message is stored for the admin inbox and a reply comes by email.", 155),
        ),
        "privacy.html": document(
            spec,
            chrome(spec, f"""<section class="section wrap page-hero">
      {_head("Privacy", "Privacy")}
      <p class="lede">What {esc(name)} stores from the form, and who can read it.</p>
      {_policy("privacy", name)}
    </section>{closer_html(spec)}""", path="/privacy"),
            path="/privacy",
            title=fit(f"Privacy policy for {name}", 60),
            description=fit(f"What {name} stores from the contact form, who can read it, and how to ask for deletion.", 155),
        ),
        "terms.html": document(
            spec,
            chrome(spec, f"""<section class="section wrap page-hero">
      {_head("Terms", "Terms")}
      <p class="lede">A message is a request. It is not a payment.</p>
      {_policy("terms", name)}
    </section>{closer_html(spec)}""", path="/terms"),
            path="/terms",
            title=fit(f"Terms for {name}", 60),
            description=fit(f"The terms for using the {name} site: a message is a request, and payment is not taken on this form.", 155),
        ),
        "admin/index.html": document(
            spec,
            chrome(spec, f"""<section class="section wrap page-hero">
      {_head("Admin", "Inbox")}
      <p class="lede">Sign in with Netlify Identity. Only an account with the admin role can load messages for {esc(name)}.</p>
      <div class="panel"><form id="login-form" class="contact">
        <label for="admin-email">Email</label>
        <input id="admin-email" name="email" type="email" autocomplete="username" required>
        <label for="admin-password">Password</label>
        <input id="admin-password" name="password" type="password" autocomplete="current-password" required>
        <button type="submit">Sign in</button>
      </form></div>
      <p id="admin-status" hidden></p>
      <div id="lead-list"></div>
    </section>""", scripts=True, path="/admin"),
            path="/admin",
            title=fit(f"Inbox for {name}", 60),
            description=fit(f"Admin sign-in for the {name} contact inbox.", 155),
            robots="noindex,nofollow",
        ),
    }
    return pages


def admin_js() -> str:
    return """const form = document.querySelector("#login-form");
const status = document.querySelector("#admin-status");
const list = document.querySelector("#lead-list");

function say(text) {
  if (!status) return;
  status.hidden = false;
  status.textContent = text;
}

async function loadLeads() {
  const response = await fetch("/.netlify/functions/inbox", { credentials: "include" });
  if (response.status === 401) {
    say("Sign in with an admin account to read messages.");
    return;
  }
  if (!response.ok) {
    say("The inbox could not be loaded.");
    return;
  }
  const payload = await response.json();
  const leads = payload.leads || [];
  if (!list) return;
  list.replaceChildren();
  if (!leads.length) {
    say("Signed in. No messages yet.");
    return;
  }
  say(leads.length + " message" + (leads.length === 1 ? "" : "s") + ".");
  leads.forEach((lead) => {
    const article = document.createElement("article");
    article.className = "card";
    const title = document.createElement("h2");
    title.textContent = lead.name || "Message";
    const meta = document.createElement("p");
    meta.textContent = [lead.email, lead.phone, lead.created_at].filter(Boolean).join(" · ");
    const body = document.createElement("p");
    body.textContent = lead.message || "";
    article.append(title, meta, body);
    list.append(article);
  });
}

if (form) {
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const data = new FormData(form);
    const response = await fetch("/.netlify/functions/session", {
      method: "POST",
      credentials: "include",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify({ email: data.get("email"), password: data.get("password") }),
    });
    if (!response.ok) {
      say("Those credentials were not accepted.");
      return;
    }
    form.reset();
    loadLeads();
  });
  loadLeads();
}
"""
