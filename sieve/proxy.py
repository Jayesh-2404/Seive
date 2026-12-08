"""Local HTTP proxy for harness-agnostic tool-result compression.

Point a harness's provider base URL at the proxy. It forwards Anthropic Messages
and OpenAI Chat/Responses requests, compresses tool results in the request body,
and streams the upstream response back. Compression is fail-open: any error
forwards the original request.
"""
from __future__ import annotations

import json
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, Response, StreamingResponse
from starlette.background import BackgroundTask

from . import __version__, tokenizer
from .compress import compress_text
from .store import log_event

BUDGET = max(100, min(4000, int(os.getenv("SIEVE_BUDGET", "800"))))
MIN_TOKENS = max(200, int(os.getenv("SIEVE_MIN_TOKENS", "1000")))
MIN_SAVED_PCT = max(0, min(95, int(os.getenv("SIEVE_MIN_SAVED_PCT", "20"))))
ANTHROPIC_URL = os.getenv("SIEVE_ANTHROPIC_URL", "https://api.anthropic.com").rstrip("/")
OPENAI_URL = os.getenv("SIEVE_OPENAI_URL", "https://api.openai.com").rstrip("/")
REQUEST_TIMEOUT = httpx.Timeout(300.0, connect=10.0)
HOP_BY_HOP = {
    "connection", "keep-alive", "proxy-authenticate", "proxy-authorization",
    "te", "trailers", "transfer-encoding", "upgrade", "host", "content-length",
}
RESPONSE_SKIP = {"content-length", "transfer-encoding", "connection"}


def _footer(text: str, result: dict) -> str:
    lines = text.count("\n") + 1
    kept = result["text"].count("\n") + 1
    return (
        f"\n\n[sieve] {result['tokens_before']} -> {result['tokens_after']} tokens "
        f"({result['saved_pct']}% fewer), {lines} -> {kept} lines. "
        f"Recover: sieve original {result['ref']}"
    )


def _compress_one(text: str) -> str | None:
    if "[sieve] " in text:
        return None
    if tokenizer.count(text) < MIN_TOKENS:
        return None
    try:
        result = compress_text(text, BUDGET, "auto")
    except Exception:
        return None
    if not result.get("changed") or not result.get("ref"):
        return None
    if result.get("saved_pct", 0) < MIN_SAVED_PCT:
        return None
    if result["tokens_before"] - result["tokens_after"] < 100:
        return None
    try:
        log_event("compress", result["tokens_before"], result["tokens_after"],
                  kind=result.get("kind", ""), ref=result["ref"])
    except Exception:
        pass
    return result["text"] + _footer(text, result)


def _compress_value(value: Any) -> tuple[Any, int]:
    if isinstance(value, str):
        compressed = _compress_one(value)
        return (compressed, 1) if compressed is not None else (value, 0)
    if isinstance(value, list):
        changed = 0
        output = []
        for item in value:
            if isinstance(item, dict) and isinstance(item.get("text"), str):
                text, count = _compress_value(item["text"])
                if count:
                    item = {**item, "text": text}
                    changed += count
            output.append(item)
        return output, changed
    return value, 0


def _compress_payload(provider: str, data: dict) -> int:
    changed = 0
    if provider == "anthropic":
        for message in data.get("messages", []):
            content = message.get("content")
            if not isinstance(content, list):
                continue
            for block in content:
                if isinstance(block, dict) and block.get("type") == "tool_result":
                    value, count = _compress_value(block.get("content"))
                    if count:
                        block["content"] = value
                        changed += count
    elif provider == "openai":
        for message in data.get("messages", []):
            if message.get("role") in ("tool", "function"):
                value, count = _compress_value(message.get("content"))
                if count:
                    message["content"] = value
                    changed += count
        for item in data.get("input", []):
            if not isinstance(item, dict):
                continue
            if item.get("type") in ("function_call_output", "computer_call_output"):
                value, count = _compress_value(item.get("output"))
                if count:
                    item["output"] = value
                    changed += count
    return changed


def _upstream_headers(request: Request, modified: bool) -> dict[str, str]:
    headers = {key: value for key, value in request.headers.items()
               if key.lower() not in HOP_BY_HOP}
    if modified:
        headers["content-type"] = "application/json"
    return headers


def _response_headers(upstream: httpx.Response) -> dict[str, str]:
    return {key: value for key, value in upstream.headers.items()
            if key.lower() not in RESPONSE_SKIP}


async def _forward(request: Request, provider: str, path: str) -> Response:
    body = await request.body()
    data: Any = None
    if body and "json" in request.headers.get("content-type", ""):
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            data = None

    modified = 0
    if isinstance(data, dict):
        try:
            modified = _compress_payload(provider, data)
        except Exception:
            modified = 0
    if modified:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")

    base = request.app.state.upstreams[provider]
    url = base + "/" + path.lstrip("/")
    if request.url.query:
        url += "?" + request.url.query

    client = request.app.state.client
    if client is None:
        client = httpx.AsyncClient(timeout=REQUEST_TIMEOUT)
        request.app.state.client = client
        request.app.state.owns_client = True

    upstream_request = client.build_request(
        "POST", url, content=body,
        headers=_upstream_headers(request, bool(modified)))
    try:
        upstream = await client.send(upstream_request, stream=True)
    except httpx.HTTPError as exc:
        return JSONResponse(
            {"error": "sieve proxy upstream error", "detail": str(exc)},
            status_code=502)

    headers = _response_headers(upstream)
    if upstream.status_code in (204, 304):
        await upstream.aclose()
        return Response(status_code=upstream.status_code, headers=headers)
    if upstream.is_stream_consumed:
        content = upstream.content
        await upstream.aclose()
        return Response(content=content, status_code=upstream.status_code,
                        headers=headers)
    return StreamingResponse(
        upstream.aiter_raw(), status_code=upstream.status_code, headers=headers,
        background=BackgroundTask(upstream.aclose))


def create_app(client: httpx.AsyncClient | None = None,
               upstreams: dict[str, str] | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        if app.state.client is None:
            app.state.client = httpx.AsyncClient(timeout=REQUEST_TIMEOUT)
            app.state.owns_client = True
        yield
        if app.state.owns_client and app.state.client is not None:
            await app.state.client.aclose()

    app = FastAPI(title="Sieve proxy", version=__version__, lifespan=lifespan)
    app.state.client = client
    app.state.owns_client = False
    app.state.upstreams = upstreams or {
        "anthropic": ANTHROPIC_URL,
        "openai": OPENAI_URL,
    }

    @app.get("/health")
    def health() -> dict:
        return {"app": "sieve-proxy", "status": "ok", "version": __version__}

    @app.post("/v1/messages")
    async def anthropic_messages(request: Request) -> Response:
        return await _forward(request, "anthropic", "v1/messages")

    @app.post("/v1/chat/completions")
    async def openai_chat(request: Request) -> Response:
        return await _forward(request, "openai", "v1/chat/completions")

    @app.post("/v1/responses")
    async def openai_responses(request: Request) -> Response:
        return await _forward(request, "openai", "v1/responses")

    @app.post("/{provider}/{path:path}")
    async def provider_path(provider: str, path: str, request: Request) -> Response:
        if provider not in app.state.upstreams:
            raise HTTPException(status_code=404, detail="unknown provider")
        return await _forward(request, provider, path)

    return app


app = create_app()


def run(host: str = "127.0.0.1", port: int = 8787) -> None:
    import uvicorn
    uvicorn.run("sieve.proxy:app", host=host, port=port, log_level="warning")


if __name__ == "__main__":
    run()
