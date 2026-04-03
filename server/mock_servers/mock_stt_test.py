"""Tests for the Mock STT server."""

import io

import pytest
from httpx import ASGITransport, AsyncClient

from server.mock_servers.mock_stt import app


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.mark.anyio
async def test_transcribe_returns_text(client):
    files = {"file": ("audio.wav", io.BytesIO(b"fake audio data"), "audio/wav")}
    resp = await client.post("/v1/audio/transcriptions", files=files)
    assert resp.status_code == 200
    data = resp.json()
    assert "text" in data
    assert isinstance(data["text"], str)


@pytest.mark.anyio
async def test_transcribe_missing_file_returns_400(client):
    resp = await client.post("/v1/audio/transcriptions")
    assert resp.status_code == 400
    assert "error" in resp.json()


@pytest.mark.anyio
async def test_transcribe_configurable_response(monkeypatch):
    monkeypatch.setenv("MOCK_STT_RESPONSE", "custom response")
    # Re-import to pick up the new env var
    import importlib
    import server.mock_servers.mock_stt as mod

    importlib.reload(mod)

    transport = ASGITransport(app=mod.app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        files = {"file": ("audio.wav", io.BytesIO(b"data"), "audio/wav")}
        resp = await c.post("/v1/audio/transcriptions", files=files)
        assert resp.json()["text"] == "custom response"
