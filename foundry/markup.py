"""Shared HTML, CSS, and client scripts for every stack."""

from __future__ import annotations

import html
import json

from foundry.craft import caution, cta, facts, layout, marquee, motif_of, plate_items, plate_label, section_titles, surface
from foundry.spec import SiteSpec, fit


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def soft_wrap(value: str) -> str:
    words = []
    for word in esc(value).split(" "):
        if len(word) >= 18:
            cut = len(word) // 2
            word = f"{word[:cut]}<wbr>{word[cut:]}"
        words.append(word)
    return " ".join(words)


def palette(spec: SiteSpec) -> dict:
    brief = getattr(spec, "brief", None)
    if brief and brief.get("colors"):
        return brief["colors"]
    return spec.colors


def brief_of(spec: SiteSpec) -> dict:
    return getattr(spec, "brief", None) or {}


def css_text(spec: SiteSpec) -> str:
    color = palette(spec)
    return f"""/* Magic UI beams, shimmer, marquee, and motion. Stops when reduced motion is requested. */
:root {{
  color-scheme: {color["scheme"]};
  --bg: {color["bg"]};
  --text: {color["text"]};
  --muted: {color["muted"]};
  --accent: {color["accent"]};
  --accent-ink: {color["accent_ink"]};
  --card: {color["card"]};
  --line: {color["line"]};
  --font: "Iowan Old Style", Palatino, "Palatino Linotype", "Liberation Serif", Georgia, serif;
  --sans: "Segoe UI", "Helvetica Neue", "Liberation Sans", system-ui, sans-serif;
  --mono: ui-monospace, "Cascadia Code", "Liberation Mono", monospace;
}}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; overflow-x: clip; }}
body {{
  margin: 0;
  color: var(--text);
  font-family: var(--sans);
  font-size: 1.0625rem;
  line-height: 1.6;
  background:
    radial-gradient(820px 480px at 8% -8%, color-mix(in srgb, var(--accent) 32%, transparent), transparent 58%),
    radial-gradient(640px 420px at 100% 8%, color-mix(in srgb, var(--accent) 16%, transparent), transparent 52%),
    var(--bg);
}}
body::before {{
  content: "";
  pointer-events: none;
  position: fixed;
  inset: 0;
  background-image: radial-gradient(color-mix(in srgb, var(--text) 18%, transparent) 1px, transparent 1px);
  background-size: 22px 22px;
  mask-image: radial-gradient(ellipse at 50% 0%, #000 0%, transparent 72%);
  opacity: 0.4;
}}
.skip {{
  position: absolute;
  left: 1rem;
  top: -4rem;
  background: var(--accent);
  color: var(--accent-ink);
  padding: 0.6rem 1rem;
  z-index: 6;
  font-weight: 700;
  border-radius: 999px;
}}
.skip:focus {{ top: 1rem; }}
.wrap {{ width: min(1120px, calc(100% - 2rem)); margin-inline: auto; position: relative; }}
header.site {{
  position: sticky;
  top: 0;
  z-index: 5;
  border-bottom: 1px solid color-mix(in srgb, var(--line) 55%, transparent);
  background: color-mix(in srgb, var(--bg) 78%, transparent);
  backdrop-filter: blur(18px);
}}
.bar {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  min-height: 72px;
}}
.brand {{
  display: inline-flex;
  align-items: center;
  gap: 0.55rem;
  min-width: 0;
  max-width: 100%;
  font-family: var(--mono);
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  text-decoration: none;
  color: var(--text);
  overflow-wrap: break-word;
}}
.brand::before {{
  content: "";
  width: 0.7rem;
  height: 0.7rem;
  border-radius: 3px;
  background: var(--accent);
  box-shadow: 0 0 16px color-mix(in srgb, var(--accent) 70%, transparent);
}}
nav ul {{ display: flex; gap: 0.35rem; list-style: none; margin: 0; padding: 0; flex-wrap: wrap; }}
nav a {{
  color: var(--text);
  text-decoration: none;
  padding: 0.45rem 0.8rem;
  border-radius: 999px;
  min-height: 44px;
  display: inline-flex;
  align-items: center;
}}
nav a:hover, nav a[aria-current="page"] {{ background: color-mix(in srgb, var(--accent) 16%, transparent); }}
nav a:focus-visible, a:focus-visible, button:focus-visible, input:focus-visible, textarea:focus-visible {{
  outline: 3px solid var(--accent);
  outline-offset: 2px;
}}
.stage {{
  position: relative;
  overflow: hidden;
  padding: 3.2rem 0 1.4rem;
}}
.stage::before {{
  content: "";
  position: absolute;
  left: -10%;
  right: -10%;
  top: -30%;
  height: 78%;
  background-image:
    linear-gradient(color-mix(in srgb, var(--accent) 22%, transparent) 1px, transparent 1px),
    linear-gradient(90deg, color-mix(in srgb, var(--accent) 22%, transparent) 1px, transparent 1px);
  background-size: 52px 52px;
  transform: perspective(480px) rotateX(58deg);
  transform-origin: center top;
  mask-image: linear-gradient(#000, transparent 78%);
  pointer-events: none;
  opacity: 0.55;
}}
.meteors {{
  position: absolute;
  inset: 0;
  overflow: hidden;
  pointer-events: none;
}}
.meteors i {{
  position: absolute;
  top: -90px;
  width: 2px;
  height: 86px;
  background: linear-gradient(var(--accent), transparent);
  opacity: 0;
  animation: meteor 7s linear infinite;
}}
.meteors i:nth-child(1) {{ left: 14%; }}
.meteors i:nth-child(2) {{ left: 36%; animation-delay: 1.8s; }}
.meteors i:nth-child(3) {{ left: 62%; animation-delay: 0.7s; }}
.meteors i:nth-child(4) {{ left: 84%; animation-delay: 2.6s; }}
.hero-grid {{
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(260px, 0.8fr);
  gap: 2.2rem;
  align-items: end;
}}
.hero-grid > * {{ min-width: 0; }}
.eyebrow {{
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  margin: 0 0 1rem;
  padding: 0.35rem 0.75rem;
  border: 1px solid color-mix(in srgb, var(--accent) 45%, transparent);
  border-radius: 999px;
  font-family: var(--mono);
  font-size: 0.75rem;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}}
.pulse {{
  width: 0.55rem;
  height: 0.55rem;
  border-radius: 50%;
  background: var(--accent);
  box-shadow: 0 0 0 0 color-mix(in srgb, var(--accent) 70%, transparent);
  animation: pulse 2.2s ease-out infinite;
}}
h1 {{
  font-family: var(--font);
  font-weight: 600;
  font-size: clamp(2.5rem, 5vw, 4.4rem);
  line-height: 0.96;
  letter-spacing: -0.04em;
  margin: 0 0 1.25rem;
  max-width: 100%;
  overflow-wrap: break-word;
}}
h1.shine {{
  background-image: linear-gradient(
    110deg,
    var(--text) 0%,
    var(--text) 42%,
    color-mix(in srgb, var(--accent) 65%, #fff) 50%,
    var(--text) 58%,
    var(--text) 100%
  );
  background-size: 220% 100%;
  background-position: 100% 0;
  animation: shiny 5.5s linear infinite;
}}
@supports ((-webkit-background-clip: text) or (background-clip: text)) {{
  h1.shine {{
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
  }}
}}
h2 {{ font-family: var(--font); font-size: clamp(1.8rem, 3vw, 2.6rem); letter-spacing: -0.03em; margin: 0 0 1rem; }}
.lede {{ font-size: 1.2rem; max-width: 62ch; color: var(--muted); }}
.actions {{ display: flex; flex-wrap: wrap; gap: 0.75rem; margin: 1.4rem 0 1.6rem; }}
.canvas-slot {{
  position: relative;
  isolation: isolate;
  overflow: hidden;
  min-height: 240px;
  padding: 0.7rem;
  border-radius: 26px;
  box-shadow: 0 30px 80px color-mix(in srgb, #000 55%, transparent);
}}
.canvas-slot::before,
.card::before,
.panel::before {{
  content: "";
  position: absolute;
  top: -55%;
  left: -55%;
  width: 210%;
  height: 210%;
  background: conic-gradient(from 0deg, transparent 0deg, transparent 300deg, var(--accent) 338deg, transparent 360deg);
  animation: spin 6s linear infinite;
  z-index: 0;
}}
.canvas-slot::after,
.panel::after {{
  content: "";
  position: absolute;
  inset: 1px;
  border-radius: 25px;
  background:
    radial-gradient(circle at 18% 30%, color-mix(in srgb, var(--accent) 42%, transparent), transparent 46%),
    radial-gradient(circle at 82% 18%, color-mix(in srgb, var(--accent) 22%, transparent), transparent 40%),
    linear-gradient(color-mix(in srgb, var(--text) 10%, transparent) 1px, transparent 1px),
    linear-gradient(90deg, color-mix(in srgb, var(--text) 10%, transparent) 1px, transparent 1px),
    var(--bg);
  background-size: auto, auto, 28px 28px, 28px 28px, auto;
  z-index: 0;
}}
canvas {{
  position: absolute;
  inset: 1px;
  z-index: 0;
  width: calc(100% - 2px);
  height: calc(100% - 2px);
  display: block;
  border-radius: 24px;
  background: transparent;
  opacity: 0.55;
}}
.plate {{
  position: relative;
  z-index: 1;
  margin: 0.2rem;
  padding: 1rem 1rem 0.35rem;
  border-radius: 18px;
  background: color-mix(in srgb, var(--card) 88%, transparent);
}}
.plate header {{
  display: flex;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 0.35rem;
  font-family: var(--mono);
  font-size: 0.72rem;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--muted);
}}
.plate ol {{ list-style: none; margin: 0; padding: 0; }}
.plate li {{
  display: grid;
  grid-template-columns: 2rem minmax(0, 1fr);
  gap: 0.65rem;
  padding: 0.65rem 0;
  border-top: 1px solid color-mix(in srgb, var(--line) 28%, transparent);
}}
.plate li span {{
  font-family: var(--mono);
  font-size: 0.75rem;
  letter-spacing: 0.08em;
  color: var(--muted);
  padding-top: 0.2rem;
}}
.plate strong {{ display: block; font-size: 1rem; }}
.plate em {{
  display: block;
  margin-top: 0.1rem;
  font-style: normal;
  font-family: var(--mono);
  font-size: 0.75rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--muted);
}}
.plate p {{ margin: 0.2rem 0 0; color: var(--text); font-size: 0.95rem; }}
.facts {{
  display: flex;
  flex-wrap: wrap;
  gap: 1.25rem 1.75rem;
  list-style: none;
  margin: 0.4rem 0 0;
  padding: 0;
}}
.facts strong {{
  display: block;
  font-family: var(--font);
  font-size: 1.35rem;
  letter-spacing: -0.03em;
}}
.facts span {{ color: var(--muted); font-size: 0.85rem; }}
.steps {{ list-style: none; margin: 1.25rem 0 0; padding: 0; }}
.steps li {{
  display: grid;
  grid-template-columns: 2rem minmax(0, 1fr);
  gap: 0.65rem;
  padding: 0.7rem 0;
  border-top: 1px solid color-mix(in srgb, var(--line) 30%, transparent);
}}
.steps span {{ font-family: var(--mono); color: var(--muted); letter-spacing: 0.08em; }}
.caution {{
  margin: 0 0 1rem;
  padding: 0.7rem 0.9rem;
  border-radius: 14px;
  border: 1px solid color-mix(in srgb, var(--accent) 45%, transparent);
  background: color-mix(in srgb, var(--accent) 12%, transparent);
  max-width: 62ch;
}}
.ledger {{ list-style: none; margin: 1.5rem 0 0; padding: 0; }}
.ledger li {{
  display: grid;
  grid-template-columns: 4.5rem minmax(0, 1fr);
  gap: 1rem;
  padding: 1.35rem 0;
  border-top: 1px solid color-mix(in srgb, var(--line) 35%, transparent);
}}
.ledger li span {{
  font-family: var(--mono);
  letter-spacing: 0.12em;
  color: var(--accent);
  padding-top: 0.45rem;
}}
.ledger h2 {{ font-size: clamp(1.45rem, 2vw, 1.9rem); margin-bottom: 0.35rem; }}
.policy {{
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.75rem;
  margin: 1.5rem 0 0;
  padding: 0;
  list-style: none;
}}
.policy li {{
  margin: 0;
  padding: 1rem 1.05rem 1.1rem;
  border-radius: 18px;
  border: 1px solid color-mix(in srgb, var(--line) 35%, transparent);
  background: color-mix(in srgb, var(--card) 78%, transparent);
}}
.policy strong {{ display: block; margin-bottom: 0.35rem; }}
.policy p {{ margin: 0; color: var(--muted); }}
.prose {{ max-width: 68ch; font-size: 1.125rem; }}
.prose p + p {{ margin-top: 1rem; }}
.closer {{ padding: 1rem 0 3.5rem; }}
.closer-grid {{
  display: flex;
  justify-content: space-between;
  align-items: end;
  gap: 1.5rem;
  padding-top: 2rem;
  border-top: 1px solid color-mix(in srgb, var(--line) 40%, transparent);
}}
.closer h2 {{ max-width: 16ch; }}
.marquee {{
  overflow: hidden;
  border-block: 1px solid color-mix(in srgb, var(--line) 50%, transparent);
  margin: 1.5rem 0 0;
  mask-image: linear-gradient(90deg, transparent, #000 8%, #000 92%, transparent);
}}
.marquee-track {{
  display: flex;
  gap: 2.4rem;
  width: max-content;
  padding: 0.95rem 0;
  animation: ticker 28s linear infinite;
  font-family: var(--mono);
  letter-spacing: 0.16em;
  text-transform: uppercase;
  font-size: 0.75rem;
  color: var(--muted);
}}
.marquee-track span {{
  display: inline-flex;
  align-items: center;
  gap: 0.7rem;
}}
.marquee-track span::before {{
  content: "";
  width: 0.38rem;
  height: 0.38rem;
  border-radius: 50%;
  background: var(--accent);
  box-shadow: 0 0 10px var(--accent);
}}
.kicker {{
  margin: 0 0 0.35rem;
  font-family: var(--mono);
  font-size: 0.75rem;
  letter-spacing: 0.18em;
  text-transform: uppercase;
  color: var(--muted);
}}
.section {{ padding: 3.5rem 0; }}
.grid {{
  display: grid;
  grid-template-columns: repeat(12, 1fr);
  gap: 1rem;
}}
.card, .panel {{
  position: relative;
  isolation: isolate;
  overflow: hidden;
  border-radius: 22px;
  transition: transform 0.35s cubic-bezier(0.16, 1, 0.3, 1);
}}
.card {{
  grid-column: span 4;
  padding: 1.4rem 1.3rem 1.25rem;
  min-height: 190px;
}}
.grid .card:first-child {{ grid-column: span 8; min-height: 250px; }}
.grid .card:nth-child(2) {{ grid-column: span 4; }}
.grid .card:nth-child(n + 3) {{ grid-column: span 6; }}
.grid .card:first-child:nth-last-child(3) {{ grid-column: span 4; min-height: 0; }}
.grid .card:nth-child(3):last-child {{ grid-column: span 4; }}
.card:hover, .panel:hover {{ transform: translateY(-6px); }}
.card::after {{
  content: "";
  position: absolute;
  inset: 1px;
  border-radius: 21px;
  background: linear-gradient(180deg, color-mix(in srgb, var(--card) 88%, var(--text)), var(--card));
  z-index: 0;
}}
.card > *, .panel > * {{ position: relative; z-index: 1; }}
.panel {{ padding: 1.3rem; }}
.panel::after {{
  background: linear-gradient(180deg, color-mix(in srgb, var(--card) 90%, var(--text)), var(--card));
  background-size: auto;
}}
.card h2, .card h3, .answer h3 {{ margin: 0 0 0.4rem; }}
.metric {{
  font-family: var(--mono);
  color: var(--text);
  font-size: 1.15rem;
  letter-spacing: -0.03em;
  margin: 0 0 0.45rem;
  position: relative;
}}
.card .metric::before {{
  content: "";
  display: block;
  width: 2rem;
  height: 3px;
  margin-bottom: 0.55rem;
  border-radius: 999px;
  background: var(--accent);
}}
.section-head {{
  display: grid;
  gap: 0.35rem;
  margin-bottom: 1.5rem;
}}
.section-head .kicker {{ margin: 0; }}
.section-head h2 {{ margin: 0; }}
.section-head::after {{
  content: "";
  height: 1px;
  margin-top: 0.85rem;
  background: linear-gradient(90deg, var(--accent), transparent 70%);
}}
.surface {{
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 0.65rem;
  margin: 0;
  padding: 0;
  list-style: none;
}}
.surface li {{
  min-width: 0;
  padding: 0.85rem 0.8rem 0.95rem;
  border-radius: 16px;
  background: color-mix(in srgb, var(--card) 80%, transparent);
  border: 1px solid color-mix(in srgb, var(--line) 35%, transparent);
}}
.surface strong {{ display: block; font-size: 0.95rem; }}
.surface span {{ display: block; margin-top: 0.2rem; color: var(--muted); font-size: 0.82rem; }}
.plans {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; counter-reset: step; }}
.plans .card, .plans .card:first-child {{ grid-column: auto; min-height: 0; border-top: 3px solid var(--accent); }}
.plans .card {{ counter-increment: step; }}
.plans .card h3::before {{
  content: counter(step, decimal-leading-zero);
  display: block;
  margin-bottom: 0.55rem;
  font-family: var(--mono);
  font-size: 0.78rem;
  letter-spacing: 0.16em;
  color: var(--muted);
}}
.page-hero {{ padding-top: 3.2rem; }}
.split {{
  display: grid;
  grid-template-columns: minmax(0, 0.9fr) minmax(0, 1.1fr);
  gap: 2rem;
  align-items: start;
}}
#lead-list {{ display: grid; gap: 1rem; margin-top: 1.2rem; }}
#lead-list .card {{ grid-column: auto; min-height: 0; }}
form.filter {{ display: flex; flex-direction: column; gap: 0.4rem; max-width: 28rem; margin-bottom: 1rem; }}
label {{ font-weight: 700; }}
input[type="search"], form.contact input, form.contact textarea {{
  font: inherit;
  color: var(--text);
  background: color-mix(in srgb, var(--bg) 72%, var(--card));
  border: 1px solid color-mix(in srgb, var(--line) 70%, transparent);
  border-radius: 14px;
  padding: 0.8rem 0.9rem;
  min-height: 48px;
  width: 100%;
}}
form.contact {{ display: grid; gap: 0.75rem; max-width: 38rem; }}
.panel form.contact {{ max-width: none; }}
form.contact textarea {{ min-height: 150px; }}
.answer {{
  border: 1px solid color-mix(in srgb, var(--line) 45%, transparent);
  border-radius: 18px;
  padding: 1rem 1.1rem;
  margin: 0.7rem 0;
  background: color-mix(in srgb, var(--card) 70%, transparent);
}}
.answer p {{ margin: 0.25rem 0 0; max-width: 72ch; }}
footer.site {{
  position: relative;
  padding: 2.4rem 0 3rem;
}}
.foot {{
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(0, 1fr);
  gap: 1.5rem 2rem;
  align-items: start;
}}
.foot nav ul {{ flex-wrap: wrap; }}
.brand-lock {{
  margin: 0;
  font-family: var(--font);
  font-size: clamp(1.6rem, 3vw, 2.2rem);
  letter-spacing: -0.03em;
  line-height: 1.05;
}}
footer.site::before {{
  content: "";
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--accent), transparent);
}}
footer p {{ margin: 0.35rem 0; color: var(--muted); max-width: 72ch; }}
footer a {{ color: var(--text); }}
.cite {{ color: var(--text); }}
form.contact button, a.button, #cite-mount button {{
  position: relative;
  overflow: hidden;
  isolation: isolate;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 48px;
  background: var(--accent);
  color: var(--accent-ink);
  border: 0;
  border-radius: 999px;
  padding: 0.8rem 1.3rem;
  font: inherit;
  font-weight: 700;
  text-decoration: none;
  cursor: pointer;
  box-shadow: 0 0 28px color-mix(in srgb, var(--accent) 42%, transparent);
  transition: transform 0.25s cubic-bezier(0.16, 1, 0.3, 1);
}}
form.contact button::after, a.button::after, #cite-mount button::after {{
  content: "";
  position: absolute;
  inset: -60% -20%;
  background: linear-gradient(90deg, transparent, color-mix(in srgb, #fff 55%, transparent), transparent);
  transform: translateX(-120%) rotate(18deg);
  animation: sweep 3.2s ease-in-out infinite;
  pointer-events: none;
}}
form.contact button:hover, a.button:hover, #cite-mount button:hover {{ transform: translateY(-2px); }}
a.ghost {{
  display: inline-flex;
  align-items: center;
  min-height: 48px;
  padding: 0.75rem 1.15rem;
  border-radius: 999px;
  border: 1px solid color-mix(in srgb, var(--text) 30%, transparent);
  color: var(--text);
  text-decoration: none;
  font-weight: 700;
}}
.honeypot {{ position: absolute; left: -10000px; top: auto; width: 1px; height: 1px; overflow: hidden; }}
#form-status {{
  margin: 0;
  padding: 0.75rem 0.9rem;
  border-radius: 14px;
  background: color-mix(in srgb, var(--accent) 16%, transparent);
  color: var(--text);
}}
#form-status[hidden], #filter-empty[hidden] {{ display: none; }}
.rise {{ animation: rise 0.7s cubic-bezier(0.16, 1, 0.3, 1) both; }}
.d2 {{ animation-delay: 0.1s; }}
.d3 {{ animation-delay: 0.18s; }}
.d4 {{ animation-delay: 0.28s; }}
@keyframes spin {{ to {{ transform: rotate(360deg); }} }}
@keyframes ticker {{ to {{ transform: translateX(-50%); }} }}
@keyframes sweep {{
  0% {{ transform: translateX(-120%) rotate(18deg); }}
  100% {{ transform: translateX(120%) rotate(18deg); }}
}}
@keyframes shiny {{
  0%, 70% {{ background-position: 120% 0; }}
  100% {{ background-position: -120% 0; }}
}}
@keyframes rise {{
  from {{ opacity: 0; transform: translateY(18px); filter: blur(8px); }}
  to {{ opacity: 1; transform: none; filter: none; }}
}}
@keyframes pulse {{
  70% {{ box-shadow: 0 0 0 10px transparent; }}
  100% {{ box-shadow: 0 0 0 0 transparent; }}
}}
@keyframes meteor {{
  0% {{ transform: translate3d(40px, -20px, 0) rotate(215deg); opacity: 0; }}
  12% {{ opacity: 0.85; }}
  100% {{ transform: translate3d(-220px, 520px, 0) rotate(215deg); opacity: 0; }}
}}
body[data-family="service"] .meteors,
body[data-family="studio"] .meteors,
body[data-family="course"] .meteors,
body[data-family="software"] .meteors {{ display: none; }}
body[data-family="service"] .stage::before,
body[data-family="studio"] .stage::before,
body[data-family="course"] .stage::before {{ opacity: 0.16; }}
body[data-family="service"] h1,
body[data-family="studio"] h1,
body[data-family="course"] h1 {{ font-family: var(--font); }}
body[data-family="software"] h1,
body[data-family="software"] h2,
body[data-family="game"] h1,
body[data-family="web3"] h1 {{ font-family: var(--sans); }}
body[data-family="service"] a.button,
body[data-family="studio"] a.button,
body[data-family="course"] a.button,
body[data-family="service"] form.contact button,
body[data-family="studio"] form.contact button,
body[data-family="course"] form.contact button {{ box-shadow: none; }}
body[data-layout="rail"] .hero-grid {{ grid-template-columns: 1fr; align-items: start; }}
body[data-layout="rail"] .plate ol {{
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 0.75rem;
}}
body[data-layout="rail"] .plate li {{
  display: block;
  border-top: 0;
  padding: 0.75rem;
  border-radius: 14px;
  background: color-mix(in srgb, var(--bg) 55%, transparent);
}}
body[data-layout="rail"] .plate li span {{ display: block; margin-bottom: 0.35rem; }}
body[data-motif="poster"] .hero-grid {{ grid-template-columns: 1fr; text-align: center; }}
body[data-motif="poster"] .lede {{ margin-inline: auto; }}
body[data-motif="poster"] .plate,
body[data-motif="poster"] .plate li,
body[data-motif="poster"] .plate p,
body[data-motif="poster"] .plate strong,
body[data-motif="poster"] .canvas-slot {{ text-align: start; }}
body[data-motif="poster"] .actions, body[data-motif="poster"] .facts {{ justify-content: center; }}
body[data-motif="stripe"] {{ box-shadow: inset 14px 0 0 var(--accent); }}
body[data-motif="band"] header.site {{ background: var(--accent); border-bottom-color: transparent; }}
body[data-motif="band"] header.site a, body[data-motif="band"] .brand {{ color: var(--accent-ink); }}
body[data-motif="quiet"] .marquee, body[data-motif="quiet"] .meteors, body[data-motif="quiet"] .canvas-slot::before {{ display: none; }}
body[data-motif="quiet"] .stage::before {{ opacity: 0; }}
body[data-motif="frame"] .stage .wrap {{
  border: 1px solid color-mix(in srgb, var(--accent) 55%, transparent);
  border-radius: 28px;
  padding: 1.4rem;
}}
body[data-motif="dense"] h1 {{ font-size: clamp(1.7rem, 3vw, 2.6rem); }}
body[data-motif="dense"] .grid .card,
body[data-motif="dense"] .grid .card:first-child,
body[data-motif="dense"] .grid .card:nth-child(n) {{ grid-column: span 3; min-height: 0; }}
body[data-motif="split"] .canvas-slot {{ order: -1; }}
body[data-motif="stack"] .hero-grid {{ grid-template-columns: 1fr; }}
@media (max-width: 900px) {{
  .hero-grid, .split, .closer-grid, .foot, .surface, .policy, body[data-layout="rail"] .plate ol {{ grid-template-columns: 1fr; }}
  .surface {{ grid-template-columns: repeat(2, minmax(0, 1fr)); }}
  .closer-grid {{ display: grid; align-items: start; }}
  .grid .card, .grid .card:first-child, .grid .card:nth-child(n) {{ grid-column: span 12; }}
  .plans {{ grid-template-columns: 1fr; }}
  h1 {{ max-width: 100%; }}
}}
@media (max-width: 640px) {{
  .bar {{ align-items: flex-start; flex-direction: column; padding: 0.8rem 0; }}
  .brand {{ letter-spacing: 0.02em; }}
  nav ul {{ width: 100%; }}
}}
@media (prefers-reduced-motion: reduce) {{
  html {{ scroll-behavior: auto; }}
  *, *::before, *::after {{
    animation: none !important;
    transition: none !important;
  }}
}}
"""


def site_js() -> str:
    return """const form = document.querySelector("#contact-form");
const status = document.querySelector("#form-status");
if (status && new URLSearchParams(location.search).get("sent") === "1") {
  status.hidden = false;
  status.textContent = "Message received. A reply will come by email.";
}
if (form) {
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const data = new FormData(form);
    if (String(data.get("company_website") || "").trim()) return;
    const response = await fetch(form.action, {
      method: "POST",
      body: data,
      headers: { Accept: "application/json" },
    });
    let payload = {};
    try { payload = await response.json(); } catch (err) { payload = {}; }
    if (status) {
      status.hidden = false;
      status.textContent = response.ok
        ? "Message received. A reply will come by email."
        : (payload.error || "The form could not be sent. Try again.");
    }
    if (response.ok) form.reset();
  });
}

const input = document.querySelector("#answer-filter");
const empty = document.querySelector("#filter-empty");
if (input) {
  input.addEventListener("input", () => {
    const query = input.value.trim().toLowerCase();
    let shown = 0;
    document.querySelectorAll("[data-faq]").forEach((node) => {
      const haystack = (node.getAttribute("data-faq") || "").toLowerCase();
      const match = query.length === 0 || haystack.includes(query);
      node.hidden = !match;
      if (match) shown += 1;
    });
    if (empty) empty.hidden = shown !== 0;
  });
}
"""


def webgpu_js() -> str:
    return """const canvas = document.querySelector("#brand-gpu");
if (!canvas) {
  /* Decorative slot is optional. */
} else if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
  canvas.dataset.webgpu = "reduced-motion";
} else {
  if ("gpu" in navigator) {
    paint(canvas).catch(() => {
      canvas.dataset.webgpu = "fallback-2d";
      paintUncommon2D(canvas);
    });
  } else {
    canvas.dataset.webgpu = "fallback-2d";
    paintUncommon2D(canvas);
  }
}

function paintUncommon2D(canvas) {
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  const styles = getComputedStyle(document.documentElement);
  const accent = (styles.getPropertyValue("--accent") || "#D4AF37").trim();
  const glyphs = " ⠁⠃⠇⠏⠟⠿⣿";
  let t = 0;
  let mx = 0.5;
  let my = 0.5;
  window.addEventListener("mousemove", (e) => {
    const r = canvas.getBoundingClientRect();
    if (r.width > 0 && r.height > 0) {
      mx = (e.clientX - r.left) / r.width;
      my = (e.clientY - r.top) / r.height;
    }
  }, { passive: true });
  function step() {
    t += 0.028;
    const w = canvas.width || 960;
    const h = canvas.height || 440;
    ctx.clearRect(0, 0, w, h);
    const cols = 42;
    const rows = 18;
    const cw = w / cols;
    const ch = h / rows;
    ctx.font = "600 " + Math.max(11, Math.floor(ch * 0.78)) + "px ui-monospace, monospace";
    ctx.fillStyle = accent;
    for (let r = 0; r < rows; r++) {
      for (let c = 0; c < cols; c++) {
        const nx = c / cols - mx;
        const ny = r / rows - my;
        const dist = Math.hypot(nx, ny);
        const v = Math.max(0, Math.min(0.99, 0.5 + 0.45 * Math.cos(dist * 13 - t * 2.4 + c * 0.18)));
        const idx = Math.floor(v * glyphs.length);
        if (idx > 0) {
          ctx.globalAlpha = 0.14 + v * 0.65;
          ctx.fillText(glyphs[idx], c * cw + cw * 0.25, r * ch + ch * 0.7);
        }
      }
    }
    ctx.globalAlpha = 1;
    requestAnimationFrame(step);
  }
  requestAnimationFrame(step);
}

async function paint(canvas) {
  const adapter = await navigator.gpu.requestAdapter();
  if (!adapter) {
    canvas.dataset.webgpu = "unavailable";
    paintUncommon2D(canvas);
    return;
  }
  const device = await adapter.requestDevice();
  const context = canvas.getContext("webgpu");
  if (!context) {
    canvas.dataset.webgpu = "unavailable";
    paintUncommon2D(canvas);
    return;
  }
  const format = navigator.gpu.getPreferredCanvasFormat();
  context.configure({ device, format, alphaMode: "premultiplied" });
  const encoder = device.createCommandEncoder();
  const view = context.getCurrentTexture().createView();
  const pass = encoder.beginRenderPass({
    colorAttachments: [{
      view,
      clearValue: { r: 0, g: 0, b: 0, a: 0 },
      loadOp: "clear",
      storeOp: "store",
    }],
  });
  pass.end();
  device.queue.submit([encoder.finish()]);
  canvas.dataset.webgpu = "ready";
}
"""


def webmcp_js() -> str:
    return """const factsNode = document.querySelector("#site-facts");
let facts = { name: "", url: "", faqs: [] };
if (factsNode) {
  try { facts = JSON.parse(factsNode.textContent || "{}"); } catch (err) { facts = facts; }
}

const tools = [
  {
    name: "get_site_summary",
    description: "Return the publisher name, canonical URL, and the answer-first summary.",
    inputSchema: { type: "object", properties: {} },
    execute: async () => ({ name: facts.name, url: facts.url, summary: facts.summary || "" }),
  },
  {
    name: "answer_question",
    description: "Return a published answer by its id from the on-page FAQ.",
    inputSchema: {
      type: "object",
      properties: { id: { type: "string" } },
      required: ["id"],
    },
    execute: async ({ id }) => {
      const hit = (facts.faqs || []).find((item) => item.id === id);
      if (!hit) return { found: false, id };
      return { found: true, id: hit.id, question: hit.question, answer: hit.answer };
    },
  },
];

const context = navigator.modelContext || document.modelContext;
let registered = false;
if (context && typeof context.registerTool === "function") {
  tools.forEach((tool) => context.registerTool(tool));
  registered = true;
} else if (context && typeof context.provideContext === "function") {
  context.provideContext({ tools });
  registered = true;
}
document.documentElement.dataset.webmcp = registered ? "registered" : "static";
"""


def json_ld(spec: SiteSpec) -> str:
    origin = spec.origin
    page = spec.canonical("/")
    brief = brief_of(spec)
    faqs = brief.get("faqs") or [
        {"question": item[1], "answer": item[2]}
        for item in spec.archetype["faqs"]
    ]
    name = brief.get("name") or spec.name
    title = brief.get("headline") or spec.page_title
    description = brief.get("lede") or spec.meta_description
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": origin + "/#organization",
                "name": name,
                "url": page,
            },
            {
                "@type": "WebSite",
                "@id": origin + "/#website",
                "name": name,
                "url": page,
                "publisher": {"@id": origin + "/#organization"},
                "inLanguage": spec.locale,
            },
            {
                "@type": "WebPage",
                "@id": page + "#webpage",
                "url": page,
                "name": title,
                "description": description,
                "isPartOf": {"@id": origin + "/#website"},
                "about": {"@id": origin + "/#organization"},
                "inLanguage": spec.locale,
            },
            {
                "@type": "BreadcrumbList",
                "@id": page + "#breadcrumb",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": 1,
                        "name": name,
                        "item": page,
                    }
                ],
            },
            {
                "@type": "FAQPage",
                "@id": page + "#faq",
                "url": page + "#answers",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "@id": page + "#faq-" + item.get("id", "q"),
                        "name": item["question"],
                        "acceptedAnswer": {"@type": "Answer", "text": item["answer"]},
                    }
                    for item in faqs
                ],
            },
        ],
    }
    return json.dumps(graph, indent=2)


def site_facts(spec: SiteSpec) -> dict:
    brief = brief_of(spec)
    faqs = brief.get("faqs") or [
        {"id": item[0], "question": item[1], "answer": item[2]}
        for item in spec.archetype["faqs"]
    ]
    return {
        "name": brief.get("name") or spec.name,
        "url": spec.canonical("/"),
        "summary": brief.get("lede") or spec.lede,
        "title": brief.get("headline") or spec.page_title,
        "template": brief.get("id") or spec.template,
        "stack": spec.stack,
        "faqs": faqs,
    }


def head_tags(spec: SiteSpec, path: str = "/", title: str | None = None, description: str | None = None, robots: str | None = None) -> str:
    page = spec.canonical(path if path else "/")
    brief = brief_of(spec)
    if title is None:
        if brief:
            raw = f"{brief['name']}: {brief['category']}"
            title = raw if 15 <= len(raw) <= 60 else fit(brief.get("headline") or raw, 60)
        else:
            title = spec.page_title
    if description is None:
        description = brief.get("lede") if brief else spec.meta_description
    description = fit(description, 155)
    robots = robots or "index,follow,max-image-preview:large"
    graph = ""
    if path in ("", "/"):
        graph = "<script type=\"application/ld+json\">\n" + json_ld(spec) + "\n  </script>"
    verify = []
    if spec.google_site_verification.strip():
        verify.append(
            f'<meta name="google-site-verification" content="{esc(spec.google_site_verification.strip())}">'
        )
    if spec.bing_site_verification.strip():
        verify.append(
            f'<meta name="msvalidate.01" content="{esc(spec.bing_site_verification.strip())}">'
        )
    extra = ("\n  " + "\n  ".join(verify)) if verify else ""
    return f"""<meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <link rel="canonical" href="{esc(page)}">
  <meta name="robots" content="{esc(robots)}">
  <meta name="theme-color" content="{palette(spec)["bg"]}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:url" content="{esc(page)}">
  <meta property="og:locale" content="{esc(spec.locale.replace("-", "_"))}">
  <meta property="og:image" content="{esc(spec.canonical("/og.svg"))}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(description)}">
  <meta name="twitter:image" content="{esc(spec.canonical("/og.svg"))}">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="manifest" href="/manifest.webmanifest">
  <link rel="alternate" type="text/plain" href="/llms.txt" title="LLM index">{extra}
  <link rel="stylesheet" href="/css/site.css">
  {graph}"""


def plate_html(spec: SiteSpec) -> str:
    brief = brief_of(spec)
    family = brief.get("family") or "software"
    name = brief.get("name") or spec.name
    label = plate_label(family)
    rows = []
    cards = plate_items(family, name)
    for index, (title, metric, copy) in enumerate(cards, start=1):
        rows.append(
            "<li>"
            f"<span>{index:02d}</span>"
            "<div>"
            f"<strong>{esc(title)}</strong>"
            f"<em>{esc(metric)}</em>"
            f"<p>{esc(copy)}</p>"
            "</div>"
            "</li>"
        )
    return (
        f'<aside class="plate" aria-label="{esc(label)}">'
        f"<header><span>{esc(label)}</span><span>{esc(name)}</span></header>"
        f"<ol>{''.join(rows)}</ol>"
        "</aside>"
    )


def closer_html(spec: SiteSpec) -> str:
    name = brief_of(spec).get("name") or spec.name
    return f"""<section class="closer">
      <div class="wrap closer-grid">
        <div>
          <p class="kicker">Next</p>
          <h2>Write {esc(name)} before anything is booked</h2>
          <p class="lede">The form stores the message for the admin inbox. The reply comes by email.</p>
        </div>
        <a class="button" href="/contact">{esc(cta(brief_of(spec).get("family") or "software"))}</a>
      </div>
    </section>"""


def chrome(spec: SiteSpec, main: str, scripts: bool = True, path: str = "/") -> str:
    brief = brief_of(spec)
    name = brief.get("name") or spec.name
    citation = f"{name}. {brief.get('category') or spec.archetype['title']}. {spec.canonical('/')}"
    facts = json.dumps(site_facts(spec), indent=2)
    current = path if path.startswith("/") else "/" + path
    if len(current) > 1:
        current = current.rstrip("/")
    links = [
        ("/", "Home"),
        ("/work", "Work"),
        ("/about", "About"),
        ("/contact", "Contact"),
    ]
    nav = "".join(
        f'<li><a href="{esc(href)}"'
        + (' aria-current="page"' if href == current else "")
        + f">{esc(label)}</a></li>"
        for href, label in links
    )
    tail = ""
    if scripts:
        tail = f"""
  <script type="application/json" id="site-facts">
{facts}
  </script>
  <script src="/js/site.js" defer></script>
  <script src="/js/webgpu.js" defer></script>
  <script src="/js/webmcp.js" defer></script>"""
    return f"""<a class="skip" href="#main">Skip to content</a>
  <header class="site">
    <div class="wrap bar">
      <a class="brand" href="{esc(spec.canonical("/"))}">{esc(name)}</a>
      <nav aria-label="Primary">
        <ul>
          {nav}
        </ul>
      </nav>
    </div>
  </header>
  <main id="main">
    {main}
  </main>
  <footer class="site">
    <div class="wrap foot">
      <div>
        <p class="brand-lock">{esc(name)}</p>
        <p>{esc(brief.get("category") or "")}</p>
      </div>
      <div>
        <nav aria-label="Footer">
          <ul>
            {nav}
          </ul>
        </nav>
        <p class="cite" id="citation">Cite this page as {esc(citation)}</p>
        <p><a href="/privacy">Privacy</a> · <a href="/terms">Terms</a> · <a href="/llms.txt">llms.txt</a> · <a href="/admin/">Inbox</a></p>
        <div id="cite-mount"></div>
      </div>
    </div>
  </footer>{tail}"""


def body_html(spec: SiteSpec) -> str:
    brief = brief_of(spec)
    name = brief.get("name") or spec.name
    headline = brief.get("headline") or spec.headline
    lede = brief.get("lede") or spec.lede
    category = brief.get("category") or spec.archetype["category"]
    cards = brief.get("cards") or spec.archetype["cards"]
    faqs = brief.get("faqs") or [
        {"id": item[0], "question": item[1], "answer": item[2]}
        for item in spec.archetype["faqs"]
    ]
    plans = brief.get("plans") or []
    card_html = []
    for title, metric, copy in cards:
        card_html.append(
            "<article class=\"card magic-card\">"
            f"<h2>{esc(title)}</h2>"
            f"<p class=\"metric\">{esc(metric)}</p>"
            f"<p>{esc(copy)}</p>"
            "</article>"
        )
    plan_html = []
    for plan in plans:
        plan_html.append(
            "<article class=\"card magic-card\">"
            f"<h3>{esc(plan['name'])}</h3>"
            f"<p>{esc(plan['detail'])}</p>"
            "</article>"
        )
    answers = []
    for item in faqs:
        haystack = esc(f"{item['question']} {item['answer']}")
        answers.append(
            f'<article class="answer" id="faq-{esc(item["id"])}" data-faq="{haystack}">'
            f"<h3>{esc(item['question'])}</h3>"
            f"<p>{esc(item['answer'])}</p>"
            "</article>"
        )
    family = brief.get("family") or "software"
    name = brief.get("name") or spec.name
    labels = "".join(f"<span>{esc(phrase)}</span>" for phrase in marquee(family, name))
    cap_title, plan_title, faq_title = section_titles(family)
    if brief.get("mark"):
        cap_title = brief["mark"]
    fact_html = "".join(
        f"<li><strong>{esc(value)}</strong><span>{esc(note)}</span></li>"
        for value, note in facts(family)
    )
    note = caution(family)
    caution_html = f'<p class="caution">{esc(note)}</p>' if note else ""
    main = f"""<section class="stage" id="overview">
      <div class="meteors" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
      <div class="wrap">
        <p class="eyebrow rise"><span class="pulse" aria-hidden="true"></span>{esc(brief.get("mark") or category)} · {esc(category)}</p>
        <h1 class="shine rise d2">{soft_wrap(headline)}</h1>
        <div class="hero-grid">
        <div>
          {caution_html}
          <p class="lede rise d3">{esc(lede)}</p>
          <div class="actions rise d4">
            <a class="button" href="/contact">{esc(cta(family))}</a>
            <a class="ghost" href="/work">See the work</a>
          </div>
          <ul class="facts">
            {fact_html}
          </ul>
        </div>
        <div class="canvas-slot">
          <canvas id="brand-gpu" width="960" height="440" aria-hidden="true"></canvas>
          {plate_html(spec)}
        </div>
        </div>
      </div>
    </section>
    <div class="marquee" aria-hidden="true">
      <div class="marquee-track">{labels}{labels}</div>
    </div>
    <section class="section wrap" id="shipped" aria-labelledby="ship-heading">
      <div class="section-head">
        <p class="kicker">What this deploy includes</p>
        <h2 id="ship-heading">The pages and the services are already in the project</h2>
      </div>
      <ul class="surface">
        {"".join(f"<li><strong>{esc(label)}</strong><span>{esc(detail)}</span></li>" for label, detail in surface())}
      </ul>
    </section>
    <section class="section wrap" id="capabilities" aria-labelledby="cap-heading">
      <div class="section-head">
        <p class="kicker">01 — Capabilities</p>
        <h2 id="cap-heading">{esc(cap_title)}</h2>
      </div>
      <div class="grid">
        {"".join(card_html)}
      </div>
    </section>
    <section class="section wrap" id="plans" aria-labelledby="plan-heading">
      <div class="section-head">
        <p class="kicker">02 — Sequence</p>
        <h2 id="plan-heading">{esc(plan_title)}</h2>
      </div>
      <div class="plans">
        {"".join(plan_html)}
      </div>
    </section>
    <section class="section wrap" id="answers" aria-labelledby="faq-heading">
      <div class="section-head">
        <p class="kicker">03 — Answers</p>
        <h2 id="faq-heading">{esc(faq_title)}</h2>
      </div>
      <form class="filter" role="search" action="#answers">
        <label for="answer-filter">Filter published answers</label>
        <input id="answer-filter" name="q" type="search" autocomplete="off" placeholder="Type a word from a question">
      </form>
      <p id="filter-empty" hidden>No published answer uses that word.</p>
      {"".join(answers)}
    </section>
    {closer_html(spec)}"""
    return chrome(spec, main, path="/")


def document(spec: SiteSpec, body: str | None = None, path: str = "/", title: str | None = None, description: str | None = None, robots: str | None = None) -> str:
    content = body_html(spec) if body is None else body
    return (
        "<!DOCTYPE html>\n"
        f'<html lang="{esc(spec.locale)}">\n'
        "<head>\n  "
        + head_tags(spec, path=path, title=title, description=description, robots=robots)
        + f'\n</head>\n<body data-family="{esc(brief_of(spec).get("family") or "software")}" data-layout="{esc(layout(brief_of(spec).get("family") or "software"))}" data-motif="{esc(brief_of(spec).get("motif") or motif_of(brief_of(spec).get("id") or ""))}">\n  '
        + content
        + "\n</body>\n</html>\n"
    )


def favicon_svg(spec: SiteSpec) -> str:
    return (
        "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 32 32\">"
        f"<rect width=\"32\" height=\"32\" rx=\"6\" fill=\"{palette(spec)['bg']}\"/>"
        f"<path d=\"M8 24 L16 6 L24 24\" fill=\"none\" stroke=\"{palette(spec)['accent']}\" stroke-width=\"3\"/>"
        "</svg>\n"
    )


def og_svg(spec: SiteSpec) -> str:
    color = palette(spec)
    brief = brief_of(spec)
    name = brief.get("name") or spec.name
    mark = brief.get("mark") or brief.get("category") or ""
    words = name.split()
    lines: list[str] = []
    current: list[str] = []
    for word in words:
        trial = " ".join([*current, word])
        if len(trial) > 26 and current:
            lines.append(" ".join(current))
            current = [word]
        else:
            current.append(word)
    if current:
        lines.append(" ".join(current))
    lines = lines[:2] or [name]
    text = []
    y = 250 if len(lines) == 1 else 220
    for line in lines:
        text.append(
            f'<text x="72" y="{y}" fill="{color["text"]}" font-family="Georgia, serif" font-size="64">{esc(line)}</text>'
        )
        y += 78
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">'
        f'<rect width="1200" height="630" fill="{color["bg"]}"/>'
        f'<rect width="18" height="630" fill="{color["accent"]}"/>'
        f'<text x="72" y="120" fill="{color["muted"]}" font-family="ui-monospace, monospace" font-size="24" letter-spacing="4">{esc(mark)}</text>'
        + "".join(text)
        + f'<text x="72" y="520" fill="{color["accent"]}" font-family="ui-monospace, monospace" font-size="22">{esc(cta(brief.get("family") or "software"))}</text>'
        "</svg>\n"
    )
