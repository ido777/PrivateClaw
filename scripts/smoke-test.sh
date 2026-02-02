#!/usr/bin/env bash
set -euo pipefail

api_base="${OPENAI_API_BASE_URL:-http://localhost:8080/v1}"
api_key="${OPENAI_API_KEY:-}"
model="${OPENCLAW_OPENAI_MODEL:-openclaw:main}"

if [[ -z "${api_key}" ]]; then
  echo "OPENAI_API_KEY is required for the smoke test."
  exit 1
fi

curl -fsS "http://localhost:8080/healthz" > /dev/null

response="$(
  curl -fsS "${api_base}/chat/completions" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${api_key}" \
    -d "{\"model\":\"${model}\",\"messages\":[{\"role\":\"user\",\"content\":\"ping\"}]}"
)"

python3 - <<'PY'
import json
import sys

data = json.loads(sys.stdin.read())
if "choices" not in data:
    raise SystemExit("Missing choices in response.")
print("Smoke test passed.")
PY <<< "${response}"
