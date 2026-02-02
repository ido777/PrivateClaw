#!/usr/bin/env bash
set -euo pipefail

branch="${OPENWEBUI_UPSTREAM_BRANCH:-main}"

git -C upstream/open-webui fetch origin "${branch}"
new_commit="$(git -C upstream/open-webui rev-parse FETCH_HEAD)"
git -C upstream/open-webui checkout "${new_commit}"

echo "Open WebUI submodule updated to ${new_commit}"
git add upstream/open-webui
