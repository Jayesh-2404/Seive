import json

import httpx
import pytest
from fastapi.testclient import TestClient

import sieve.proxy as proxy

LONG = ("PASS tests/test_ok.py::test_ok\n" * 1200) + \
    "FAILED tests/test_auth.py::test_login - AssertionError: expected 401, got 500\n"


@pytest.fixture(autouse=True)
def _quiet(monkeypatch):
    monkeypatch.setattr(proxy, "log_event", lambda *args, **kwargs: None)


def make_app(handler):
    upstream = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    app = proxy.create_app(
        client=upstream,
        upstreams={"anthropic": "https://anthropic.test",
                   "openai": "https://openai.test"},
    )
    return TestClient(app), upstream


def test_health() -> None:
    def handler(request):
        return httpx.Response(200, json={"ok": True})

    client, _ = make_app(handler)
    with client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["app"] == "sieve-proxy"


def test_openai_tool_message_is_compressed() -> None:
    captured = {}

    def handler(request):
        captured["body"] = request.content
        captured["auth"] = request.headers.get("authorization")
        return httpx.Response(200, json={"ok": True})

    client, _ = make_app(handler)
    payload = {"model": "x", "messages": [
        {"role": "tool", "tool_call_id": "1", "content": LONG},
    ]}
    with client:
        response = client.post("/v1/chat/completions", json=payload,
                               headers={"authorization": "Bearer test"})
    assert response.status_code == 200
    body = json.loads(captured["body"])
    content = body["messages"][0]["content"]
    assert "[sieve] " in content
    assert "Recover: sieve original " in content
    assert len(content) < len(LONG)
    assert captured["auth"] == "Bearer test"


def test_anthropic_tool_result_is_compressed() -> None:
    captured = {}

    def handler(request):
        captured["body"] = request.content
        captured["key"] = request.headers.get("x-api-key")
        return httpx.Response(200, json={"ok": True})

    client, _ = make_app(handler)
    payload = {"model": "x", "max_tokens": 10, "messages": [
        {"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": "1", "content": LONG},
        ]},
    ]}
    with client:
        response = client.post("/v1/messages", json=payload,
                               headers={"x-api-key": "secret"})
    assert response.status_code == 200
    body = json.loads(captured["body"])
    content = body["messages"][0]["content"][0]["content"]
    assert "[sieve] " in content
    assert captured["key"] == "secret"


def test_openai_responses_function_output_is_compressed() -> None:
    captured = {}

    def handler(request):
        captured["body"] = request.content
        return httpx.Response(200, json={"ok": True})

    client, _ = make_app(handler)
    payload = {"input": [
        {"type": "function_call_output", "call_id": "1", "output": LONG},
    ]}
    with client:
        response = client.post("/v1/responses", json=payload)
    assert response.status_code == 200
    body = json.loads(captured["body"])
    assert "[sieve] " in body["input"][0]["output"]


def test_small_tool_message_is_untouched() -> None:
    captured = {}

    def handler(request):
        captured["body"] = request.content
        return httpx.Response(200, json={"ok": True})

    client, _ = make_app(handler)
    payload = {"messages": [{"role": "tool", "content": "ok"}]}
    with client:
        client.post("/v1/chat/completions", json=payload)
    body = json.loads(captured["body"])
    assert body["messages"][0]["content"] == "ok"


def test_invalid_json_is_forwarded() -> None:
    captured = {}

    def handler(request):
        captured["body"] = request.content
        return httpx.Response(200, json={"ok": True})

    client, _ = make_app(handler)
    raw = b"{not json"
    with client:
        response = client.post("/v1/chat/completions", content=raw,
                               headers={"content-type": "application/json"})
    assert response.status_code == 200
    assert captured["body"] == raw


def test_compressor_error_fails_open(monkeypatch) -> None:
    captured = {}

    def handler(request):
        captured["body"] = request.content
        return httpx.Response(200, json={"ok": True})

    def boom(*args, **kwargs):
        raise RuntimeError("boom")

    monkeypatch.setattr(proxy, "compress_text", boom)
    client, _ = make_app(handler)
    payload = {"messages": [{"role": "tool", "content": LONG}]}
    with client:
        response = client.post("/v1/chat/completions", json=payload)
    assert response.status_code == 200
    body = json.loads(captured["body"])
    assert body["messages"][0]["content"] == LONG


def test_upstream_error_returns_502() -> None:
    def handler(request):
        raise httpx.ConnectError("no route", request=request)

    client, _ = make_app(handler)
    with client:
        response = client.post("/v1/messages", json={"messages": []})
    assert response.status_code == 502


def test_streaming_response_is_passed_through() -> None:
    def handler(request):
        return httpx.Response(
            200, content=b"data: hello\n\n",
            headers={"content-type": "text/event-stream"})

    client, _ = make_app(handler)
    with client:
        response = client.post("/v1/messages", json={"messages": []})
    assert response.status_code == 200
    assert response.content == b"data: hello\n\n"


def test_explicit_provider_prefix_routes_upstream() -> None:
    captured = {}

    def handler(request):
        captured["host"] = request.url.host
        return httpx.Response(200, json={"ok": True})

    client, _ = make_app(handler)
    with client:
        response = client.post("/anthropic/v1/messages", json={"messages": []})
    assert response.status_code == 200
    assert captured["host"] == "anthropic.test"


def test_unknown_provider_is_404() -> None:
    def handler(request):
        return httpx.Response(200, json={"ok": True})

    client, _ = make_app(handler)
    with client:
        response = client.post("/unknown/v1/messages", json={})
    assert response.status_code == 404
