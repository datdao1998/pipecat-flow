"""Configuration module for the Voice Agent system.

Loads and validates configuration from environment variables.
"""

import os
from dataclasses import dataclass
from urllib.parse import urlparse


@dataclass
class VoiceAgentConfig:
    """Configuration for the Voice Agent system."""

    # STT Service
    stt_base_url: str
    stt_api_key: str

    # LLM Service
    llm_base_url: str
    llm_api_key: str
    llm_model: str

    # TTS Service
    tts_base_url: str
    tts_voice: str

    # Agent Behavior
    system_prompt: str

    # VAD Settings
    vad_confidence: float = 0.7
    vad_stop_secs: float = 0.2

    # Server Settings
    signaling_port: int = 7860
    session_idle_timeout: int = 300


def validate_url(url: str) -> bool:
    """Validate that a string is a syntactically valid URL with http/https scheme and host."""
    try:
        parsed = urlparse(url)
        return parsed.scheme in ("http", "https") and bool(parsed.hostname)
    except Exception:
        return False


def load_config() -> VoiceAgentConfig:
    """Load configuration from environment variables.

    Raises ValueError if any required environment variables are missing
    or if any URL values are not syntactically valid.
    """
    required_keys = [
        "STT_BASE_URL",
        "LLM_BASE_URL",
        "LLM_API_KEY",
        "LLM_MODEL",
        "TTS_BASE_URL",
        "TTS_VOICE",
        "SYSTEM_PROMPT",
    ]

    missing = [key for key in required_keys if not os.environ.get(key)]
    if missing:
        raise ValueError(
            f"Missing required configuration: {', '.join(missing)}"
        )

    config = VoiceAgentConfig(
        stt_base_url=os.environ["STT_BASE_URL"],
        stt_api_key=os.environ.get("STT_API_KEY", "not-needed"),
        llm_base_url=os.environ["LLM_BASE_URL"],
        llm_api_key=os.environ["LLM_API_KEY"],
        llm_model=os.environ["LLM_MODEL"],
        tts_base_url=os.environ["TTS_BASE_URL"],
        tts_voice=os.environ["TTS_VOICE"],
        system_prompt=os.environ["SYSTEM_PROMPT"],
        vad_confidence=float(os.environ.get("VAD_CONFIDENCE", "0.7")),
        vad_stop_secs=float(os.environ.get("VAD_STOP_SECS", "0.2")),
        signaling_port=int(os.environ.get("SIGNALING_PORT", "7860")),
        session_idle_timeout=int(os.environ.get("SESSION_IDLE_TIMEOUT", "300")),
    )

    # Validate all URL fields
    url_fields = {
        "STT_BASE_URL": config.stt_base_url,
        "LLM_BASE_URL": config.llm_base_url,
        "TTS_BASE_URL": config.tts_base_url,
    }
    invalid_urls = [name for name, url in url_fields.items() if not validate_url(url)]
    if invalid_urls:
        raise ValueError(
            f"Invalid URL(s) in configuration: {', '.join(invalid_urls)}"
        )

    return config
