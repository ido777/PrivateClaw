from __future__ import annotations

import json
from typing import Any, AsyncIterator

import httpx
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse, StreamingResponse

from .config import settings


app = FastAPI(title="OpenClaw OpenAI Proxy", version="0.1.0")


def _require_api_key(authorization: str | None) -> None:
    if not settings.proxy_api_key:
        return
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")
    token = authorization.replace("Bearer ", "", 1).strip()
    if token != settings.proxy_api_key:
        raise HTTPException(status_code=403, detail="Invalid token")


def _openclaw_headers(
    session_key: str | None,
) -> dict[str, str]:
    headers: dict[str, str] = {"Content-Type": "application/json"}
    if settings.openclaw_gateway_token:
        headers["Authorization"] = f"Bearer {settings.openclaw_gateway_token}"
    if settings.openclaw_agent_id:
        headers["x-openclaw-agent-id"] = settings.openclaw_agent_id
    if session_key:
        headers["x-openclaw-session-key"] = session_key
    return headers


@app.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/chat/completions")
async def chat_completions(
    request: Request, authorization: str | None = Header(default=None)
) -> JSONResponse | StreamingResponse:
    _require_api_key(authorization)
    payload: dict[str, Any] = await request.json()

    # OpenClaw expects a model string (agent selector) in the OpenAI field.
    if not payload.get("model"):
        payload["model"] = settings.openclaw_openai_model

    session_key = request.headers.get("x-openclaw-session-key")
    headers = _openclaw_headers(session_key)
    url = f"{settings.openclaw_gateway_url}/v1/chat/completions"
    stream = bool(payload.get("stream"))

    async with httpx.AsyncClient(timeout=settings.timeout_seconds) as client:
        if stream:
            stream_ctx = client.stream(
                "POST", url, headers=headers, content=json.dumps(payload)
            )
            return StreamingResponse(
                _stream_openclaw(stream_ctx),
                media_type="text/event-stream",
            )

        response = await client.post(url, headers=headers, json=payload)
        try:
            content = response.json()
        except json.JSONDecodeError:
            content = {"error": response.text}
        return JSONResponse(status_code=response.status_code, content=content)


async def _stream_openclaw(stream_ctx: Any) -> AsyncIterator[bytes]:
    async with stream_ctx as response:
        if response.status_code >= 400:
            detail = await response.aread()
            raise HTTPException(status_code=response.status_code, detail=detail.decode())

        async for chunk in response.aiter_raw():
            if chunk:
                yield chunk
