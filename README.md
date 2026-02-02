# ClawShield 

Secure, local-first Web UI for OpenClaw agents. This repo glues together two
fast-moving upstreams without forking:
- OpenClaw: https://github.com/openclaw/openclaw (submodule)
- Open WebUI: https://github.com/open-webui/open-webui (submodule)

## What it is
ClawShield provides a local, security-first chat interface that talks to your
OpenClaw Gateway while keeping local models first-class via Ollama.

## Quickstart
1) Initialize submodules:
```
./scripts/init-submodules.sh
```
2) Copy env file and edit secrets:
```
cp .env.example .env
```
3) Start the stack:
```
docker compose up --build
```
4) Open `http://localhost:3000`.

Note: OpenClaw Gateway must be running locally with the OpenAI-compatible
endpoint enabled (`/v1/chat/completions`).

## Architecture
```
User -> Open WebUI -> OpenClaw Proxy -> OpenClaw Gateway -> OpenClaw Agents
             |                         |
             +--> Ollama (local LLMs)  +--> External LLMs (optional)
```

More details in:
- `docs/ARCHITECTURE.md`
- `docs/PROJECT.md`
- `docs/SECURITY.md`
- `docs/CI_CD.md`
- `docs/UPSTREAMS.md`
- `docs/UPGRADE_WORKFLOW.md`

## Repo layout
```
.
├── .github/workflows/         # CI/CD workflows
├── docs/                      # Architecture, security, upgrades
├── glue/openclaw-proxy/        # OpenAI-compatible proxy for OpenClaw
├── scripts/                   # Submodule and upgrade utilities
├── upstream/                  # Git submodules (OpenClaw + Open WebUI)
├── docker-compose.yml
└── .env.example
```

## Security notes (TL;DR)
- Local-only by default; no third-party chat platforms.
- Keep secrets in `.env` or CI secrets, never in git.
- OpenClaw tokens are scoped to the proxy, not exposed to Open WebUI.

## Updating upstreams safely
```
./scripts/upgrade-openclaw.sh
./scripts/upgrade-openwebui.sh
./scripts/smoke-test.sh
```

## Contributing
1) Follow the docs in `docs/UPGRADE_WORKFLOW.md`.
2) Keep changes minimal and well-documented.
3) Do not modify upstream submodule code directly.

## Please review
Per project rules, review and approve the docs in `docs/` after changes.
