# CI/CD

## Workflows
- `ci.yml`: lint the glue code and run smoke test.
- `weekly-upstream-check.yml`: weekly check for upstream submodule updates.

## Linting
The proxy uses `ruff` and `mypy` (add if desired). For now, `ruff` is wired.

## Smoke test
The smoke test brings up the Docker Compose stack and hits:
- `GET /healthz` on the proxy
- `POST /v1/chat/completions` via OpenClaw

This requires an OpenClaw Gateway to be reachable. On GitHub-hosted runners,
use a self-hosted runner or run OpenClaw in Docker per upstream docs.
