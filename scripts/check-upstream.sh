#!/usr/bin/env bash
set -euo pipefail

openclaw_branch="${OPENCLAW_UPSTREAM_BRANCH:-main}"
openwebui_branch="${OPENWEBUI_UPSTREAM_BRANCH:-main}"

openclaw_current="$(git -C upstream/openclaw rev-parse HEAD)"
openclaw_latest="$(git ls-remote https://github.com/openclaw/openclaw "refs/heads/${openclaw_branch}" | awk '{print $1}')"

openwebui_current="$(git -C upstream/open-webui rev-parse HEAD)"
openwebui_latest="$(git ls-remote https://github.com/open-webui/open-webui "refs/heads/${openwebui_branch}" | awk '{print $1}')"

echo "OpenClaw current:  ${openclaw_current}"
echo "OpenClaw latest:   ${openclaw_latest}"
echo "Open WebUI current:${openwebui_current}"
echo "Open WebUI latest: ${openwebui_latest}"

if [[ "${openclaw_current}" != "${openclaw_latest}" ]]; then
  echo "OpenClaw has updates available."
  exit 2
fi

if [[ "${openwebui_current}" != "${openwebui_latest}" ]]; then
  echo "Open WebUI has updates available."
  exit 3
fi
