"""Mock LLM server simulating an OpenAI-compatible chat completions API."""

import json
import os

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse

MOCK_LLM_RESPONSE = os.environ.get(
    "MOCK_LLM_RESPONSE", "Hello! I'm a mock assistant. How can I help you?"
)

app = FastAPI(title="Mock LLM Server")


@app.post("/v1/chat/completions")
async def chat_completions(request: Request):
    try:
        body = await request.json()
    except Exception:
        return JSONResponse(
            status_code=400,
            content={"error": "Invalid JSON body."},
        )

    if "messages" not in body:
        return JSONResponse(
            status_code=400,
            content={"error": "Missing required 'messages' field."},
        )

    if body.get("stream"):
        return StreamingResponse(
            _stream_response(MOCK_LLM_RESPONSE),
            media_type="text/event-stream",
        )

    return {
        "id": "chatcmpl-mock",
        "object": "chat.completion",
        "choices": [
            {
                "index": 0,
                "message": {"role": "assistant", "content": MOCK_LLM_RESPONSE},
                "finish_reason": "stop",
            }
        ],
    }


async def _stream_response(text: str):
    for word in text.split():
        chunk = {
            "id": "chatcmpl-mock",
            "object": "chat.completion.chunk",
            "choices": [{"delta": {"content": word + " "}, "index": 0}],
        }
        yield f"data: {json.dumps(chunk)}\n\n"
    yield "data: [DONE]\n\n"


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("MOCK_LLM_PORT", "8002"))
    uvicorn.run(app, host="0.0.0.0", port=port)
