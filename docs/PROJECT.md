# Project Overview

## Purpose
Create a glue layer that integrates OpenClaw and Open WebUI without forking,
with local models as first-class.

## Constraints
- Never modify upstream submodules directly.
- Keep upgrades automated, safe, and well-documented.
- Prefer configuration and thin adapters over code changes.

## Guidelines
- Keep secrets out of git.
- Keep the proxy OpenAI-compatible and minimal.
- Document any new integration decisions in `docs/`.
