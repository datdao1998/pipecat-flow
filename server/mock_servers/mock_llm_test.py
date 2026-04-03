"""Tests for the Mock LLM server."""

import json

import pytest
from httpx import ASGITransport, AsyncClient

from server.mock_servers.mock_llm import app


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.mark.anyio
async def test_non_streaming_response(client):
    resp = await client.post(
        "/v1/chat/completions",
        json={"messages": [{"role": "user", "content": "Hi"}]},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == "chatcmpl-mock"
    assert data["object"] == "chat.completion"
    assert len(data["choices"]) == 1
    choice = data["choices"][0]
    assert choice["index"] == 0
    assert choice["message"]["role"] == "assistant"
    assert isinstance(choice["message"]["content"], str)
    assert choice["finish_reason"] == "stop"


@pytest.mark.anyio
async def test_streaming_response(client):
    resp = await client.post(
        "/v1/chat/completions",
        json={"messages": [{"role": "user", "content": "Hi"}], "stream": True},
    )
    assert resp.status_code == 200
    assert "text/event-stream" in resp.headers["content-type"]

    lines = resp.text.strip().split("\n")
    data_lines = [l for l in lines if l.startswith("data: ")]
    assert len(data_lines) >= 2  # at least one chunk + [DONE]

    # All lines except the last should be valid JSON chunks
    for line in data_lines[:-1]:
        payload = json.loads(line[len("data: "):])
        assert payload["id"] == "chatcmpl-mock"
        assert payload["object"] == "chat.completion.chunk"
        assert "delta" in payload["choices"][0]
        assert "content" in payload["choices"][0]["delta"]

    # Last data line must be [DONE]
    assert data_lines[-1] == "data: [DONE]"


@pytest.mark.anyio
async def test_missing_messages_returns_400(client):
    resp = await client.post("/v1/chat/completions", json={"model": "test"})
    assert resp.status_code == 400
    assert "error" in resp.json()


@pytest.mark.anyio
async def test_invalid_json_returns_400(client):
    resp = await client.post(
        "/v1/chat/completions",
        content=b"not json",
        headers={"content-type": "application/json"},
    )
    assert resp.status_code == 400
    assert "error" in resp.json()


@pytest.mark.anyio
async def test_configurable_response(monkeypatch):
    monkeypatch.setenv("MOCK_LLM_RESPONSE", "custom llm response")
    import importlib
    import server.mock_servers.mock_llm as mod

    importlib.reload(mod)

    transport = ASGITransport(app=mod.app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        resp = await c.post(
            "/v1/chat/completions",
            json={"messages": [{"role": "user", "content": "Hi"}]},
        )
        assert resp.json()["choices"][0]["message"]["content"] == "custom llm response"
