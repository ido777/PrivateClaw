# Security Notes

## Threat model
- Local-first UI: data stays on your machine unless you configure external LLMs.
- No third-party chat platforms by default.
- Secrets are stored in `.env` and never committed.

## Secrets handling
- Never commit `.env`.
- Use CI secrets for any tokens.
- Rotate tokens on upstream upgrades.

## Network exposure
- Open WebUI listens on `http://localhost:3000` by default.
- OpenClaw Gateway should be bound to localhost or LAN per your preference.
- The proxy requires an API key if `PROXY_API_KEY` is set.

## Hardening ideas
- Put the proxy behind a reverse proxy with auth if you expose it.
- Use OpenClaw's gateway auth token and keep it only inside the proxy.
- Disable external providers unless required.
