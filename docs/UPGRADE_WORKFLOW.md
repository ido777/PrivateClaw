# Upgrade Workflow

## Goals
- Keep submodules pinned to known-good commits.
- Keep upgrades fast and safe.
- Make upgrades easy for LLM agents.

## Steps
1) Fetch and pin latest upstream commits:
```
./scripts/upgrade-openclaw.sh
./scripts/upgrade-openwebui.sh
```

2) Update lock notes in PR description:
- What changed upstream (high-level).
- Any config changes required.
- Any migrations for UI data.

3) Run smoke test:
```
./scripts/smoke-test.sh
```

4) Create a PR with submodule commit updates.

## Automated weekly check
The workflow `weekly-upstream-check` compares pinned submodule commits to the
latest upstream `main` branches and opens a PR when updates are available.
