---
name: ClawShield Repo Scaffold
overview: Design and document a new GitHub repo (ClawShield/ClawShield) that integrates Open WebUI and OpenClaw via git submodules and configuration, using OpenClaw's built-in OpenAI Chat Completions API so Open WebUI can talk to the Gateway directly with minimal glue code. Local models (Ollama) are first-class; Docker Compose provides a one-command dev experience.
todos: []
isProject: false
---

# ClawShield Repository Design and Scaffold Plan

## A) Repo structure proposal

- **Root**: This repo (e.g. `ClawShield/esf` or `ClawShield/private-claw`) holds only glue: config, scripts, docs, and Docker Compose. No fork of upstream code.
- **Submodules** (both pinned to specific commits):
  - `upstream/openclaw` → [https://github.com/openclaw/openclaw](https://github.com/openclaw/openclaw)
  - `upstream/open-webui` → [https://github.com/open-webui/open-webui](https://github.com/open-webui/open-webui)
- **Glue layout**:
  - `compose/` — Docker Compose files and override fragments.
  - `config/` — Config overlays (e.g. OpenClaw JSON snippet to enable HTTP chat completions; Open WebUI env defaults).
  - `scripts/` — Submodule init/update, upgrade workflow, and optional health/smoke scripts.
  - `docs/` — Architecture, upgrade, security, and contribution docs (LLM-agent friendly).
  - `.env.example` at root — All required env vars; secrets never committed.
- **Naming**: Use a single product name consistently in README (e.g. **ClawShield** as the project, **ClawShield** as the security/local-first positioning). Recommended: **ClawShield** for the repo and "secure local interface for OpenClaw agents" as tagline.

Proposed directory tree:

```
/
├── .env.example
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── upstream-check.yml
├── compose/
│   ├── docker-compose.yml
│   └── docker-compose.override.example.yml
├── config/
│   ├── openclaw-chat-completions.json
│   └── README.md
├── docs/
│   ├── ARCHITECTURE.md
│   ├── UPGRADE.md
│   └── SECURITY.md
├── scripts/
│   ├── init-submodules.sh
│   ├── update-submodules.sh
│   └── upgrade-upstream.sh
├── upstream/
│   ├── openclaw/          (submodule)
│   └── open-webui/        (submodule)
├── README.md
├── CONTRIBUTING.md
└── LICENSE
```

---

## B) Git plan

- **Submodules**: Add both upstreams as submodules under `upstream/openclaw` and `upstream/open-webui`. Pin each to a **specific commit** (tag or commit SHA) in `.gitmodules` and in the repo state; document the pin in `docs/UPGRADE.md` or a `UPSTREAM_PINS.md`.
- **Scripts**:
  - `scripts/init-submodules.sh`: `git submodule update --init --recursive` (idempotent).
  - `scripts/update-submodules.sh`: Fetch and report current vs pinned; optionally `git submodule update --remote` for a specific submodule; no auto-commit (CI or human runs upgrade workflow).
  - `scripts/upgrade-upstream.sh`: Bump one or both submodules to a chosen ref (tag/SHA), run smoke test if available, then instruct to commit and open PR. Script is non-destructive and documents steps for LLM agents.
- **Upgrade workflow**: Document in `docs/UPGRADE.md`: (1) Run `upgrade-upstream.sh` with target refs or use `update-submodules.sh` to fetch; (2) Run tests (e.g. `docker compose up -d && ./scripts/smoke.sh`); (3) Commit submodule pointer updates; (4) Open PR. CI can run on PR to validate.

---

## C) Integration architecture

**Strategies considered**

1. **Direct OpenClaw OpenAI endpoint**
  OpenClaw Gateway already exposes `POST /v1/chat/completions` (see [OpenClaw OpenAI HTTP API](https://docs.openclaw.ai/gateway/openai-http-api)). Open WebUI is OpenAI-compatible and can use a custom base URL + API key. **No adapter code**: enable the endpoint via config and point Open WebUI at the Gateway. Pros: minimal maintenance, no protocol translation. Cons: requires Gateway in same network as Open WebUI (e.g. same Docker network) and correct auth (Bearer token).
2. **OpenResponses → OpenAI adapter**
  Build a small service that accepts OpenAI Chat Completions from Open WebUI and translates to OpenClaw’s OpenResponses `POST /v1/responses`. Pros: one protocol to maintain if OpenClaw’s OpenAI endpoint were removed. Cons: extra moving part and ongoing protocol mapping.
3. **Use only OpenClaw WebChat**
  OpenClaw ships a WebChat UI over the same Gateway. Skip Open WebUI and document WebChat. Pros: zero integration. Cons: does not meet the goal of “Open WebUI as primary interface” and loses Open WebUI features (RAG, multi-model, etc.).

**Recommended: Strategy 1 (direct OpenAI endpoint)**

- Easiest development and maintenance; best security posture (fewer components); fastest path to a working demo.
- Leverages upstream: OpenClaw’s native OpenAI-compatible endpoint and Open WebUI’s “OpenAI API URL + API Key” connection.

**Data flow (target)**

```mermaid
flowchart LR
  subgraph browser [Browser]
    User[User]
  end
  subgraph compose [Docker Compose]
    OW[Open WebUI]
    GW[OpenClaw Gateway]
    OLL[Ollama]
  end
  User --> OW
  OW -->|"OpenAI API (local models)"| OLL
  OW -->|"OpenAI API (OpenClaw agent)"| GW
  GW -->|"optional: external LLM"| Ext[External LLM]
  GW -->|"optional: local model"| OLL
```



- **Open WebUI**: Primary UI. Two “connections”: (1) **Ollama** (or host Ollama) — first-class local models; (2) **OpenClaw Gateway** — OpenAI-compatible URL `http://openclaw-gateway:18789`, API key = Gateway auth token.
- **OpenClaw Gateway**: Serves `/v1/chat/completions` (enabled via config overlay). Uses its own model config (external LLMs and/or local, e.g. Ollama) per OpenClaw docs; no proxy layer required for basic chat.
- **Ollama**: Runs in stack (or on host). Used by Open WebUI for local models and optionally by OpenClaw for local inference.

**OpenAI-compatible proxy (this repo)**

- **Not required** for Milestone 1: OpenClaw already provides the endpoint. If later you need a proxy (e.g. path rewriting, rate limiting, or multi-tenant auth), add a small service in `compose/` that:
  - Exposes `POST /v1/chat/completions` (and optional `GET /v1/models`).
  - Forwards to `http://openclaw-gateway:18789/v1/chat/completions` with `Authorization: Bearer <token>`.
  - Uses same streaming and message format as OpenAI; errors translated to OpenAI-style JSON.

**Language/framework for any future adapter**

- Prefer **TypeScript/Node** to align with OpenClaw (Node ≥22, TypeScript); or **Python** to align with Open WebUI backend. For “config-only” Milestone 1, no adapter implementation is required.

---

## D) Implementation plan to Milestone 1

1. **Scaffold repo**: Create directory layout; add `.gitignore` (e.g. `.env`, `*.local`).
2. **Add submodules**: `git submodule add` for `openclaw` and `open-webui` under `upstream/`; pin to current `main` or latest stable tags; document pins.
3. **Config overlay for OpenClaw**: Add `config/openclaw-chat-completions.json` with:
  - `gateway.http.endpoints.chatCompletions.enabled: true`
  - (Optional) `gateway.auth.mode` and token/password if needed for Open WebUI.
4. **Docker Compose**:
  - **open-webui**: Use upstream image (e.g. `ghcr.io/open-webui/open-webui:main`) or build from submodule; env: `OLLAMA_BASE_URL`, `OPENAI_API_BASE_URL` (Gateway URL), `OPENAI_API_KEY` (Gateway token); mount volume for data.
  - **openclaw-gateway**: Build from `upstream/openclaw` (or use official image if available) with config that merges `config/openclaw-chat-completions.json`; expose port 18789; set Gateway auth via env.
  - **ollama**: Optional service or document “use host Ollama”; if in Compose, use official Ollama image and expose 11434.
  - Single network; no secrets in compose file—use env file from `.env.example`.
5. **Env and secrets**: `.env.example` with `OPENCLAW_GATEWAY_TOKEN`, `OLLAMA_BASE_URL`, and any Open WebUI vars; README instructs `cp .env.example .env` and to keep `.env` out of git.
6. **One-command run**: `docker compose -f compose/docker-compose.yml up -d` (and optional `--env-file .env`). Document in README.
7. **Smoke validation**: Script or manual step: start stack, send one non-streaming `POST /v1/chat/completions` to the Gateway (with Bearer token), then in Open WebUI add connection to OpenClaw and send one chat message. Minimal “working” proof: user sees reply from OpenClaw in Open WebUI.

**Minimal viable scope for M1**

- Submodules added and pinned; init script works.
- Compose brings up Open WebUI + OpenClaw Gateway (+ optional Ollama).
- OpenClaw config enables chat completions; Open WebUI can add OpenClaw as a connection and complete one chat round-trip.
- `.env.example` and README quickstart (1–2 commands).

---

## E) CI/CD plan

- **Lint/test glue code**: If/when glue code exists (e.g. a small adapter or scripts), run shellcheck on scripts and any linter for that language. No lint on submodule code.
- **Smoke test in CI**: Job that runs `docker compose up -d`, waits for health, then:
  - Calls `http://openclaw-gateway:18789/v1/chat/completions` (or proxy) with a minimal message and asserts 200 and a non-empty content/delta.
  - Optionally uses Open WebUI’s API to post a message and assert response (if API is stable and documented).
- **Scheduled upstream check**: Weekly workflow that:
  - Fetches latest from both submodule remotes.
  - Compares current pinned commit vs `origin/main` (or chosen branch).
  - Opens a PR that updates submodule refs and bumps pins, or at least posts an issue/comment with the diff and instructions (e.g. “Run `scripts/upgrade-upstream.sh` and open a PR”). All automated and documented for LLM agents.

Workflow names (suggested):

- `ci.yml`: On push/PR — lint glue, `docker compose config` validate, optional smoke.
- `upstream-check.yml`: Scheduled — check upstream refs, open PR or report.

---

## F) README template (high level)

- **What it is**: ClawShield (or ClawShield) — a secure, local-first Web UI for OpenClaw agents. This repo is the glue layer; it depends on [OpenClaw](https://github.com/openclaw/openclaw) and [Open WebUI](https://github.com/open-webui/open-webui) as **git submodules** (no forks).
- **Quickstart**: Prerequisites (Docker, Git). Clone with `--recurse-submodules` or run `./scripts/init-submodules.sh`. Copy `.env.example` to `.env`, set required vars. Run `docker compose -f compose/docker-compose.yml up -d`. Open WebUI at `http://localhost:3000`; add connection to OpenClaw (Gateway URL + token); chat.
- **Architecture**: ASCII or Mermaid diagram: Browser → Open WebUI → (Ollama | OpenClaw Gateway); OpenClaw optional external/local LLM.
- **Security**: Threat model: local-only; no external chat platforms; secrets only in env (never in repo); Gateway token and Open WebUI admin handled via env; link to `docs/SECURITY.md`.
- **Updating upstream**: Short steps + link to `docs/UPGRADE.md`: run `scripts/update-submodules.sh` / `scripts/upgrade-upstream.sh`, test, commit, PR.
- **Contributing**: Link to `CONTRIBUTING.md` (code of conduct, how to open issues/PRs, how to run tests and upgrade workflow).

---

## G) Docker Compose architecture (concrete)

- **Services**:
  - **open-webui**: Image from upstream or submodule build; ports `3000:8080`; env `OLLAMA_BASE_URL`, `OPENAI_API_BASE_URL`, `OPENAI_API_KEY` (Gateway token); volume `open-webui-data`; depends on gateway (and optionally ollama).
  - **openclaw-gateway**: Build from `upstream/openclaw` (Dockerfile in submodule or a thin wrapper in this repo that copies config); port `18789`; env for auth and config path; volume for OpenClaw state if needed; optional depends on ollama.
  - **ollama** (optional): Image `ollama/ollama`; port `11434`; volume `ollama-data`.
- **Networks**: One internal network (e.g. `ClawShield`) so Open WebUI can reach Gateway and Ollama by service name.
- **Volumes**: Named volumes for Open WebUI data, OpenClaw workspace/state, and Ollama models—no host mounts required for default quickstart; document override for host Ollama.

---

## H) GitHub Actions workflows (concrete)

- `**.github/workflows/ci.yml**`:
  - On push/PR to main (and maybe `v*`): checkout with submodules; run `scripts/init-submodules.sh`; run lint (e.g. shellcheck on `scripts/*.sh`); `docker compose -f compose/docker-compose.yml config`; optionally `docker compose up -d` and smoke script; report success/failure.
- `**.github/workflows/upstream-check.yml**`:
  - Scheduled (e.g. weekly); checkout with submodules; fetch `upstream/openclaw` and `upstream/open-webui`; compare current commit to `origin/main`; if different, create branch, update submodule refs, push branch, open PR with body describing changes and upgrade steps; or post summary to an issue.

---

## Summary

- **Repo**: Glue-only; OpenClaw and Open WebUI as submodules under `upstream/`, pinned by commit.
- **Integration**: Use OpenClaw’s built-in `POST /v1/chat/completions`; Open WebUI connects to the Gateway as an OpenAI-compatible backend; local models (Ollama) first-class via Open WebUI and optionally OpenClaw.
- **Milestone 1**: Submodules + config overlay + Docker Compose + one-command up + smoke-validated chat from Open WebUI to OpenClaw.
- **CI**: Lint glue, validate Compose, smoke test; weekly upstream check with PR or report for safe, documented upgrades.

