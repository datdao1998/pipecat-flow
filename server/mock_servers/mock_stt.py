"""Mock STT server simulating an OpenAI Whisper-compatible transcription API."""

import os

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse

MOCK_STT_RESPONSE = os.environ.get("MOCK_STT_RESPONSE", "This is a mock transcription.")

app = FastAPI(title="Mock STT Server")


@app.post("/v1/audio/transcriptions")
async def transcribe(file: UploadFile = File(None)):
    if file is None:
        return JSONResponse(
            status_code=400,
            content={"error": "Missing required 'file' field."},
        )

    return {"text": MOCK_STT_RESPONSE}


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("MOCK_STT_PORT", "8001"))
    uvicorn.run(app, host="0.0.0.0", port=port)
