"""Tests for the Mock TTS server."""

import struct

import pytest
from httpx import ASGITransport, AsyncClient

from server.mock_servers.mock_tts import app, generate_wav_silence


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


def _parse_wav_header(data: bytes):
    """Parse and validate a WAV file header, returning key fields."""
    assert len(data) >= 44, "WAV data too short for header"
    (
        riff_id, riff_size, wave_id,
        fmt_id, fmt_size, audio_format, num_channels,
        sample_rate, byte_rate, block_align, bits_per_sample,
        data_id, data_size,
    ) = struct.unpack("<4sI4s4sIHHIIHH4sI", data[:44])
    return {
        "riff_id": riff_id,
        "wave_id": wave_id,
        "fmt_id": fmt_id,
        "audio_format": audio_format,
        "num_channels": num_channels,
        "sample_rate": sample_rate,
        "bits_per_sample": bits_per_sample,
        "data_id": data_id,
        "data_size": data_size,
    }


# --- Unit tests for generate_wav_silence ---

def test_generate_wav_silence_valid_header():
    wav = generate_wav_silence(duration_secs=0.5)
    h = _parse_wav_header(wav)
    assert h["riff_id"] == b"RIFF"
    assert h["wave_id"] == b"WAVE"
    assert h["fmt_id"] == b"fmt "
    assert h["audio_format"] == 1  # PCM
    assert h["num_channels"] == 1
    assert h["sample_rate"] == 16000
    assert h["bits_per_sample"] == 16
    assert h["data_id"] == b"data"
    assert h["data_size"] == 16000  # 0.5s * 16000 * 2 bytes / 2 bytes per sample * block_align


def test_generate_wav_silence_data_is_zeros():
    wav = generate_wav_silence(duration_secs=0.1)
    audio_data = wav[44:]
    assert all(b == 0 for b in audio_data)


# --- Endpoint tests ---

@pytest.mark.anyio
async def test_synthesize_returns_wav(client):
    resp = await client.post("/api/tts", json={"text": "Hello world"})
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "audio/wav"
    h = _parse_wav_header(resp.content)
    assert h["riff_id"] == b"RIFF"
    assert h["wave_id"] == b"WAVE"
    assert h["audio_format"] == 1


@pytest.mark.anyio
async def test_synthesize_with_voice_field(client):
    resp = await client.post(
        "/api/tts", json={"text": "Hello", "voice": "en_US-lessac-medium"}
    )
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "audio/wav"


@pytest.mark.anyio
async def test_synthesize_missing_text_returns_400(client):
    resp = await client.post("/api/tts", json={"voice": "en_US-lessac-medium"})
    assert resp.status_code == 400
    assert "error" in resp.json()


@pytest.mark.anyio
async def test_synthesize_empty_text_returns_400(client):
    resp = await client.post("/api/tts", json={"text": ""})
    assert resp.status_code == 400
    assert "error" in resp.json()


@pytest.mark.anyio
async def test_synthesize_invalid_json_returns_400(client):
    resp = await client.post(
        "/api/tts",
        content=b"not json",
        headers={"content-type": "application/json"},
    )
    assert resp.status_code == 400
    assert "error" in resp.json()


@pytest.mark.anyio
async def test_synthesize_longer_text_produces_larger_wav(client):
    short_resp = await client.post("/api/tts", json={"text": "Hi"})
    long_resp = await client.post(
        "/api/tts", json={"text": "This is a much longer sentence for testing."}
    )
    assert len(long_resp.content) > len(short_resp.content)
