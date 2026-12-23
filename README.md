<div align="center">

<img src="public/assets/zoth-bolt-hero.svg" alt="Zoth Bolt hero banner" width="100%" />

<h1>Zoth Bolt (zoth-webgen)</h1>

<p>Local-first AI web application workbench, motion template engine, and 18-tool Model Context Protocol (MCP) server on the open-source <code>bolt.diy</code> foundation.</p>

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg?style=flat-square)](LICENSE)
[![Version](https://img.shields.io/badge/version-3.0.0-blue.svg?style=flat-square)](package.json)
[![Node](https://img.shields.io/badge/node-%3E%3D18.18.0-333333.svg?style=flat-square)](package.json)
[![pnpm](https://img.shields.io/badge/pnpm-9.14.4-orange.svg?style=flat-square)](package.json)

</div>

| Providers (`server.py`) | Templates (`server.py`) |
|---|---|
| 11 (`/api/providers`) | 6 (`/api/templates`) |

| MCP tools (`packages/mcp-server/index.mjs`) | Dev server (`vite.config.ts`) |
|---|---|
| 18 over stdio (JSON-RPC 2.0) | `http://127.0.0.1:5173` |

## 30-Second Quickstart

```bash
git clone https://github.com/NullAITech/zoth-webgen.git
cd zoth-webgen
pnpm install
pnpm run dev        # pre-start.cjs + remix vite:dev -> http://127.0.0.1:5173
```

Static + REST alternative (defaults `--host 127.0.0.1 --port 5173`):

```bash
python3 server.py
curl -s http://127.0.0.1:5173/health
curl -s http://127.0.0.1:5173/api/providers
curl -s http://127.0.0.1:5173/api/templates
```

```mermaid
flowchart LR
    U[Prompt in chat UI] --> R[Remix + WebContainer<br/>127.0.0.1:5173]
    R --> C[Cloud providers<br/>OpenAI / Anthropic / Gemini / OpenRouter / DeepSeek]
    R --> L[Local runtimes<br/>Ollama 127.0.0.1:11434 · LM Studio · CLI agents]
    R --> O[Web app output + preview]
    S[server.py<br/>127.0.0.1:5173] --> H["/health · /api/providers · /api/templates"]
    M[MCP clients<br/>Claude Code · Cursor · Hermes · agy] -->|"stdio · WEBGEN_URL"| P[packages/mcp-server/index.mjs<br/>18 tools]
    P --> R
```

## What It Does

1. **Multi-provider and local CLI routing.** Cloud endpoints (OpenAI, Anthropic, Gemini, OpenRouter, DeepSeek, Groq, Mistral, xAI, Together AI) plus local Ollama (`http://127.0.0.1:11434`) and LM Studio servers, plus local CLI agents (`agy`, `hermes`, `claude`, `ollama`, `git`, `bash` via `webgen_run_tool`, and `claude-cli`, `opencode`, `cline`, `aider`, `codex-cli`, `gemini-cli` prompt paths) with a deterministic sub-50ms `zoth-bolt-instant` path.
2. **Motion and shader seeding.** Six deterministic HTML5/Canvas/SVG motion templates (`app/components/motion/`, `MotionShowreelModal.tsx`): 15-second launch showreel, Unicode `U+2800` Braille / Bayer 4x4 dither shader stage, 16-bit pixel arcade stage, isometric multi-layer SVG exploded view, neighborhood commerce drop, and client-side SaaS utility. The design catalog (380+ entries via `webgen_get_design_catalog`) spans frameworks, UI systems including Google Material 3, motion engines, typography pairings, and media packs; apply entries with `webgen_apply_design_preset`.
3. **Asset vault and live URL blueprinting.** 200,000+ Iconify vector icons, built-in 16x16 crisp-edge pixel SVGs, procedural WebAudio cues, and `/api/zoth/url-blueprint` DOM, palette, and typography extraction (`app/routes/api.zoth.url-blueprint.ts`, `zoth_bolt_deconstruct_live_url`).
4. **Production guardrail (`ZothGuardrailBar`, `/api/zoth/self-critique`).** Audits workspace HTML against an 8-point checklist (`robots.txt`, `netlify.toml`, `Schema.org @graph` with `WebApplication` + `FAQPage`, OpenGraph headers, `alt` attribute coverage, viewport meta, attribution) with single-click remediation (`app/routes/api.zoth.self-critique.ts`).

## Commands & Routes

| Interface | Command / request (source on disk) | Result |
|---|---|---|
| Install | `pnpm install` (`packageManager: pnpm@9.14.4`) | Dependencies installed |
| Dev | `pnpm run dev` (`package.json` → `pre-start.cjs` + `remix vite:dev`) | Workbench at `http://127.0.0.1:5173` |
| Build | `pnpm run build` (`remix vite:build`) | Client bundle in `build/client` |
| Serve | `pnpm run start` (`wrangler pages dev ./build/client`) | Preview of production build |
| Typecheck | `pnpm run typecheck` (`tsc`) | Type errors, if any |
| Lint | `pnpm run lint` (`eslint app`) | Lint report for `app/` |
| Tests | `pnpm run test` (`vitest --run`) | Unit suite result |
| Static server | `python3 server.py [--host 127.0.0.1] [--port 5173]` (`server.py`) | Static `public/` + REST API |
| Health | `GET /health`, `GET /api/health` (`server.py`, `app/routes/api.health.ts`) | `{"status": "healthy", ...}` |
| Data | `GET /api/providers`, `GET /api/templates` (`server.py`) | 11 providers, 6 templates |
| Remix APIs | `/api/zoth/url-blueprint`, `/api/zoth/self-critique`, `/api/webgen/control`, `/api/webgen/events`, `/api/zoth/bridge` (`app/routes/`) | Blueprint, critique, control, events, bridge |
| MCP | `node packages/mcp-server/index.mjs` with `WEBGEN_URL=http://127.0.0.1:5173` | 18 tools over stdio |

## MCP Server Integration (18 Tools, Model Context Protocol)

Register `packages/mcp-server/index.mjs` (Model Context Protocol JSON-RPC 2.0 over stdio) in Claude Code, Cursor, Hermes, or `agy`. The server reads `WEBGEN_URL` (default `http://localhost:5173`) and forwards calls to `/api/webgen/control`, `/api/zoth/url-blueprint`, and `/api/zoth/self-critique`:

```json
{
  "mcpServers": {
    "zoth-bolt": {
      "command": "node",
      "args": ["/path/to/zoth-webgen/packages/mcp-server/index.mjs"],
      "env": {
        "WEBGEN_URL": "http://127.0.0.1:5173"
      }
    }
  }
}
```

Exposed tools:

- `zoth_bolt_search_free_icons`, `zoth_bolt_get_svg_pixel_library`, `zoth_bolt_list_motion_templates`, `zoth_bolt_deconstruct_live_url`, `zoth_bolt_self_critique_and_polish`
- `webgen_set_prompt`, `webgen_trigger_submit`, `webgen_prompt_and_build`, `webgen_run_tool`, `webgen_select_framework`, `webgen_apply_design_preset`, `webgen_get_design_catalog`, `webgen_insert_media_pack`, `webgen_get_status`, `webgen_list_files`, `webgen_read_file`, `webgen_write_file`, `webgen_get_preview_url`

## Verification & Tests

```bash
pnpm run typecheck
pnpm run lint
pnpm run test
gitleaks detect --source . --no-banner --redact
```

## Repository Map

<details>
<summary>Top-level files and directories</summary>

```text
zoth-webgen/
├── README.md                        # this file
├── package.json                     # scripts (dev/build/start/typecheck/lint/test), Node >=18.18.0
├── server.py                        # static public/ server + /health, /api/providers, /api/templates (:5173)
├── vite.config.ts                   # dev host 127.0.0.1, port 5173, strictPort
├── pre-start.cjs  bindings.sh       # dev startup helpers
├── public/assets/zoth-bolt-hero.svg# hero banner
├── app/routes/api.zoth.*            # url-blueprint, self-critique, bridge, everywhere, soul
├── app/routes/api.webgen.*          # control, events
├── app/routes/api.health.ts         # Remix health loader
├── app/components/motion/           # motion template components
├── packages/mcp-server/index.mjs    # 18-tool MCP server (stdio)
├── mcp/server.mjs                   # MCP helper
├── docker-compose.yaml Dockerfile   # port 5173 mappings
├── .env.example                     # OLLAMA_API_BASE_URL=http://127.0.0.1:11434, PORT=5173
├── docs/  tests/e2e/  electron/     # docs, Playwright specs, desktop shell
└── LICENSE                          # MIT
```

</details>

## Lineage, License & Support

- **Foundation**: Built on open-source [`bolt.diy`](https://github.com/stackblitz-labs/bolt.diy) (MIT License).
- **Open access**: Free and unlocked by default with zero paywalls, zero license modals, and zero telemetry locks.
- **License**: MIT — see [LICENSE](LICENSE) (StackBlitz, Inc. and bolt.diy contributors, 2024).
- **Support**: [Buy Us a Coffee via Stripe](https://buy.stripe.com/3cIfZg27PdKo2D64Ocfw40X)

Engineered by **Neal Frazier Tech** ([@1nc0gn30](https://github.com/1nc0gn30) · [1nc0gn30.si](https://1nc0gn30.si)) · [NullAI Platform](https://nullai.tech) · [Zoth Studio](https://zoth.tech)
