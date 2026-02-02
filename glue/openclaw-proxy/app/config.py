from __future__ import annotations

import os


def _get_env(name: str, default: str | None = None) -> str | None:
    value = os.getenv(name, default)
    if value is None or value == "":
        return None
    return value


class Settings:
    def __init__(self) -> None:
        self.listen_host = os.getenv("PROXY_LISTEN_HOST", "0.0.0.0")
        self.listen_port = int(os.getenv("PROXY_LISTEN_PORT", "8080"))
        self.proxy_api_key = _get_env("PROXY_API_KEY")
        self.timeout_seconds = float(os.getenv("PROXY_REQUEST_TIMEOUT_SECONDS", "120"))

        self.openclaw_gateway_url = os.getenv(
            "OPENCLAW_GATEWAY_URL", "http://host.docker.internal:18789"
        ).rstrip("/")
        self.openclaw_gateway_token = _get_env("OPENCLAW_GATEWAY_TOKEN")
        self.openclaw_agent_id = _get_env("OPENCLAW_AGENT_ID")
        self.openclaw_openai_model = os.getenv("OPENCLAW_OPENAI_MODEL", "openclaw:main")


settings = Settings()
