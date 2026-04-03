"""Mock TTS server simulating a Piper HTTP TTS server API."""

import os
import struct

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response

app = FastAPI(title="Mock TTS Server")


def generate_wav_silence(duration_secs: float = 1.0, sample_rate: int = 16000, bits_per_sample: int = 16) -> bytes:
    """Generate a minimal valid WAV file containing silence."""
    num_channels = 1
    byte_rate = sample_rate * num_channels * bits_per_sample // 8
    block_align = num_channels * bits_per_sample // 8
    num_samples = int(sample_rate * duration_secs)
    data_size = num_samples * block_align
    # RIFF header (12 bytes) + fmt chunk (24 bytes) + data chunk header (8 bytes)
    header_size = 36
    riff_size = header_size + data_size

    header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF",
        riff_size,
        b"WAVE",
        b"fmt ",
        16,  # fmt chunk size
        1,  # PCM format
        num_channels,
        sample_rate,
        byte_rate,
        block_align,
        bits_per_sample,
        b"data",
        data_size,
    )
    return header + b"\x00" * data_size


@app.post("/api/tts")
async def synthesize(request: Request):
    try:
        body = await request.json()
    except Exception:
        return JSONResponse(
            status_code=400,
            content={"error": "Invalid JSON body."},
        )

    if not isinstance(body, dict) or not body.get("text"):
        return JSONResponse(
            status_code=400,
            content={"error": "Missing or empty required 'text' field."},
        )

    text = body["text"]
    # Duration proportional to text length: ~1 second per 20 characters, minimum 0.5s
    duration = max(0.5, len(text) / 20.0)
    wav_data = generate_wav_silence(duration_secs=duration)

    return Response(content=wav_data, media_type="audio/wav")


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("MOCK_TTS_PORT", "8003"))
    uvicorn.run(app, host="0.0.0.0", port=port)
