# Voice Agent System

A real-time, browser-based voice assistant that enables spoken conversations with an AI agent. All AI services (STT, LLM, TTS) run self-hosted — no data leaves your infrastructure.

## Architecture

```
Browser (React) ←—WebRTC—→ Pipecat Backend ←—HTTP—→ Self-Hosted AI Services
                                │
                    ┌───────────┼───────────┐
                    ▼           ▼           ▼
                STT (Whisper)  LLM (Ollama) TTS (Piper)
```

The backend orchestrates a voice pipeline: **Transport Input → VAD → STT → LLM → TTS → Transport Output**. Silero VAD handles turn-taking with interruption support. WebRTC provides peer-to-peer audio transport via Pipecat's SmallWebRTCTransport.

## Prerequisites

- Python >= 3.10
- Node.js (for the client)

## Quick Start

### 1. Configure environment

```bash
cp .env.example .env
# Edit .env with your service endpoints (see below)
```

### 2. Start the server

```bash
cd server
pip install -e ".[dev]"
python -m server.bot
```

### 3. Start the client

```bash
cd client
npm install
npm run dev
```

The client dev server proxies `/api` requests to `http://localhost:7860` (the Pipecat signaling server).

## Development with Mock Servers

Mock servers let you run the full pipeline without real AI models:

```bash
# In separate terminals:
python -m server.mock_servers.mock_stt   # STT on :8001
python -m server.mock_servers.mock_llm   # LLM on :8002
python -m server.mock_servers.mock_tts   # TTS on :8003
```

Ports are configurable via `MOCK_STT_PORT`, `MOCK_LLM_PORT`, `MOCK_TTS_PORT` environment variables.

## Configuration

All configuration is via environment variables. See [`.env.example`](.env.example) for the full list.

### Required

| Variable | Description |
|----------|-------------|
| `STT_BASE_URL` | Speech-to-Text service URL (OpenAI-compatible) |
| `LLM_BASE_URL` | LLM service URL (OpenAI-compatible) |
| `LLM_API_KEY` | LLM API key (can be a dummy value for self-hosted) |
| `LLM_MODEL` | LLM model name (e.g. `llama3`) |
| `TTS_BASE_URL` | Text-to-Speech service URL (Piper HTTP) |
| `TTS_VOICE` | TTS voice model identifier |
| `SYSTEM_PROMPT` | System prompt for the LLM agent |

### Optional

| Variable | Default | Description |
|----------|---------|-------------|
| `STT_API_KEY` | `not-needed` | STT API key |
| `VAD_CONFIDENCE` | `0.7` | VAD confidence threshold (0.0–1.0) |
| `VAD_STOP_SECS` | `0.2` | Silence duration before end-of-speech |
| `SIGNALING_PORT` | `7860` | Signaling server port |
| `SESSION_IDLE_TIMEOUT` | `300` | Idle session timeout in seconds |

## Project Structure

```
client/                     React frontend (Vite + TypeScript + Tailwind)
  src/
    components/             UI components (VoiceAgent, Transcript)
    hooks/                  Custom React hooks (useVoiceAgent)
    config.ts               Client-side configuration
server/                     Python backend
  bot.py                    Pipecat runner entry point
  pipeline.py               STT → LLM → TTS pipeline construction
  config.py                 Environment-based config loading & validation
  mock_servers/             FastAPI mock services for local development
```

## Testing

```bash
# Run all server tests from project root
pytest

# Run a specific test file
pytest server/config_test.py
```

Tests use `httpx.AsyncClient` with `ASGITransport` for in-process testing of FastAPI apps — no live servers needed.

## Tech Stack

**Server**: Python, Pipecat AI, FastAPI, Silero VAD, SmallWebRTCTransport
**Client**: React 18, TypeScript, Vite, Tailwind CSS, Pipecat Client SDK
**Testing**: pytest, pytest-asyncio, Hypothesis
