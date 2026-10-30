<div align="center">
  <img src="assets/zoth-quicksite-hero.svg" alt="Zoth QuickSite Starter Hero Banner" width="100%" />
</div>

<br />

<div align="center">
  <a href="https://zoth.nullai.tech/tools/zoth-webgen"><img src="https://img.shields.io/badge/Zoth_QuickSite-Port_:8092-38BDF8?style=for-the-badge&logo=lightning&logoColor=black" alt="Port 8092" /></a>
  <a href="https://buy.stripe.com/3cIfZg27PdKo2D64Ocfw40X"><img src="https://img.shields.io/badge/☕_Buy_Us_a_Coffee-Stripe-D4AF37?style=for-the-badge" alt="Stripe Coffee" /></a>
  <a href="https://zoth.nullai.tech/tools/zoth-webgen"><img src="https://img.shields.io/badge/Solana-Tip_Wallet-14F195?style=for-the-badge&logo=solana&logoColor=black" alt="Solana Tip" /></a>
  <a href="https://nullai.tech"><img src="https://img.shields.io/badge/Engineered_by-Neal_Frazier_Tech-10B981?style=for-the-badge&logo=github&logoColor=black" alt="Neal Frazier Tech" /></a>
</div>

# ⚡ Zoth QuickSite Starter (`:8092`)

> **Sub-Second Static Template & `@teknium` Shader Launcher — The Lightweight Companion to Zoth Bolt (`:5173`).**  
> ☕ **100% Free & Open Access**: Zero paywalls, zero license locks. Support sovereign development via [Buy Us a Coffee (Stripe)](https://buy.stripe.com/3cIfZg27PdKo2D64Ocfw40X) or Solana Tip (`GG2eQbVh8ut1BK6j1A2tz7pSySdLpD38BgyEhGcxdXoK`).

---

## 📖 What It Does

**Zoth QuickSite Starter** is an ultra-fast, local-first static web page compiler and instant launcher running on port `8092`. It allows developers to create high-aesthetic landing pages in less than 50 milliseconds without complex build steps or node dependencies:

- **Instant Zero-Build Compilation**: Generates complete, self-contained HTML5 single-file landing pages with embedded CSS, SVGs, and responsive Bento grids.
- **Uncommon Web Shaders**: Integrates live `@teknium` Canvas shaders including Unicode Braille wave (`U+2800`), 4x4 Bayer ordered dithering, kinetic ASCII, and constellation meshes.
- **Curated High-Craft Archetypes**: Includes pre-built templates for food delivery (`Sprig`, `Hatch`), boutique cellars (`Hush`), developer micro-SaaS (`JWT Guard`), and portfolio landing pages.
- **Multi-Format Export & Edge Deploy**: Exports clean `.HTML`, bundled `.ZIP` archives, or deploys directly to Netlify CDN via 1-click API.

---

## ⚙️ How It Works

1. **Template Catalog (`catalog/` & `foundry/`)**: Houses pre-tested HTML5 templates with CSS custom properties for instant dynamic accent and typography theming.
2. **Compiler Engine (`webgen_engine.py`)**: Injects user brand parameters, color schemes, AEO Schema.org metadata, and kinetic shader canvases into target templates.
3. **Local Daemon (`server.py`)**: Runs on `127.0.0.1:8092` providing REST endpoints (`/api/compile`, `/api/oneshot`, `/api/templates`, `/api/deploy`, `/health`).
4. **Handoff Bridge**: Handoffs static pages to **Zoth Bolt (`:5173`)** whenever full-stack backend APIs, WebContainers, or multi-page architectures are needed.

---

## 💻 ZothOS CLI & Subcommands

Zoth QuickSite is available system-wide via `/usr/local/bin/zoth-webgen` and `webgen`:

```bash
# Check version and status
zoth-webgen --version
zoth-webgen --status
zoth-webgen --json

# List available production templates
webgen --list-prod-templates

# Generate a single-file site from template
webgen --template saas-dashboard --headline "Apex Fleet Analytics" --out ./fleet.html

# One-shot site synthesis
webgen --one-shot "Artisan bakery with sourdough delivery" --shader braille --out ./bakery.html

# Launch local starter server on port 8092
zoth-webgen serve --port 8092
```

---

## 🏛️ Overview: Two-Speed Web Creation in Zoth Studio & ZothOS

| Engine | Loopback Port | Best Used For |
| :--- | :---: | :--- |
| **🚀 Zoth QuickSite Starter** *(this repo)* | **`:8092`** | **<1-second single-file landing pages**, curated template archetypes (`Sprig`, `Hatch`, `Hush`, `JWT Guard`, `AEO Studio`), `@teknium` 60fps shader toggling (`Braille`, `Dither`, `ASCII`, `Constellation`), and instant 1-click Netlify CDN publishing or `.HTML`/`.ZIP` download. |
| **⚡ Zoth Bolt** (`~/NullAITech/bolt.diy`) | **`:5173`** | **Full-Stack AI & Motion Architect** (built on open-source `bolt.diy`) with in-browser Node.js WebContainers, 23+ Cloud LLMs, 9 Local CLI Agents, 6 Cinema Motion Templates, 200k+ SVG/Pixel-Art Assets, Live URL Deconstructor, and Visual Click-to-Edit Mode. |

---

## 🚀 Quick Start

```bash
cd ~/NullAITech/zoth-webgen
python3 server.py --port 8092
# Open http://127.0.0.1:8092
```

---

<div align="center">
  <sub>Engineered by <b>Neal Frazier Tech</b> (<a href="https://github.com/1nc0gn30">@1nc0gn30</a>) &bull; <a href="https://nullai.tech">NullAI Platform</a> &bull; <a href="https://zoth.nullai.tech">Zoth Studio v2</a></sub>
</div>
