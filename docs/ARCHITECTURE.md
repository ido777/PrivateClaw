# Architecture

## Overview
ClawShield (ClawShield) is a glue repo that integrates:
- OpenClaw (agent runtime + gateway)
- Open WebUI (chat UI)
- Optional OpenClaw proxy (this repo) for auth and policy
- Local model service (Ollama)

The goal is a local, security-first UI that can speak to OpenClaw without
forking upstream projects.

## Integration strategies
1) Direct OpenAI-compatible endpoint (recommended)
   - Use OpenClaw's built-in OpenAI-compatible endpoint.
   - Configure Open WebUI to talk directly to OpenClaw.
   - Pros: smallest surface area, fastest demo, no custom protocol.
   - Cons: UI needs the OpenClaw token (store in env/secret).

2) Thin OpenAI proxy (recommended for production)
   - Use this repo's `openclaw-proxy` as Open WebUI's OpenAI provider.
   - The proxy adds authentication, rate limits, and future policy checks.
   - Pros: hides OpenClaw token, provides a stable integration point.
   - Cons: small extra service to maintain.

3) Open WebUI provider plugin
   - Build a provider plugin that directly targets OpenClaw.
   - Pros: deeper UI features (agent selection, sessions).
   - Cons: requires Open WebUI extension surface and more maintenance.

4) OpenClaw WebChat channel (simplest UI)
   - OpenClaw includes a built-in WebChat UI.
   - Pros: zero integration work.
   - Cons: Open WebUI is still desired for richer local-model UX and provider
     management, so this repo uses Open WebUI as the primary interface.

### Selected path
Use strategy #2 by default. It can be switched to strategy #1 for fastest
experiments without changing upstream code. The proxy is intentionally thin
and OpenAI-compatible to keep maintenance low.

## Data flow
```
User
  -> Open WebUI (UI + provider manager)
     -> OpenClaw Proxy (OpenAI-compatible)
        -> OpenClaw Gateway (OpenAI-compatible endpoint)
           -> OpenClaw runtime (agents, tools, routing)
              -> Local models (Ollama) or external providers
```

### Local models first-class
Open WebUI connects directly to Ollama for local models. OpenClaw can also be
configured to use local models or external providers. Both are supported.

## OpenAI-compatible proxy contract
The proxy exposes:
- `POST /v1/chat/completions`
- `GET /healthz`

It forwards requests to the OpenClaw Gateway OpenAI endpoint:
- `POST {OPENCLAW_GATEWAY_URL}/v1/chat/completions`

Headers:
- `Authorization: Bearer <proxy-api-key>` (from Open WebUI)
- Proxy adds `Authorization: Bearer <openclaw-token>`
- Optional: `x-openclaw-agent-id` if configured
- Optional: pass-through `x-openclaw-session-key`

Streaming:
- If `stream: true`, the proxy streams SSE and passes chunks as-is.

Error handling:
- Non-2xx responses are returned with the upstream status code and body.

## Languages and frameworks
Align with upstream:
- OpenClaw uses Node/TypeScript (gateway) but exposes an OpenAI HTTP API.
- Open WebUI uses a Python backend and web frontend.

This repo uses Python + FastAPI for the proxy to match Open WebUI's stack and
to keep the glue surface minimal.
