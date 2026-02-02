# Upstreams and Submodules

This repo depends on two upstream projects and uses Git submodules:
- OpenClaw: https://github.com/openclaw/openclaw
- Open WebUI: https://github.com/open-webui/open-webui

Submodules live under `upstream/`:
- `upstream/openclaw`
- `upstream/open-webui`

## Init and update
```
./scripts/init-submodules.sh
```

## Upgrade workflow
1) Fetch the latest upstream commits:
```
./scripts/upgrade-openclaw.sh
./scripts/upgrade-openwebui.sh
```
2) Run CI locally:
```
./scripts/smoke-test.sh
```
3) Open a PR with the submodule changes.
