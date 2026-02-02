#!/usr/bin/env bash
set -euo pipefail

branch="${OPENCLAW_UPSTREAM_BRANCH:-main}"

git -C upstream/openclaw fetch origin "${branch}"
new_commit="$(git -C upstream/openclaw rev-parse FETCH_HEAD)"
git -C upstream/openclaw checkout "${new_commit}"

echo "OpenClaw submodule updated to ${new_commit}"
git add upstream/openclaw
