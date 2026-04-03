"""Unit tests for the configuration module."""

import os
import pytest
from server.config import VoiceAgentConfig, load_config, validate_url


REQUIRED_ENV = {
    "STT_BASE_URL": "http://localhost:8001/v1",
    "LLM_BASE_URL": "http://localhost:8002/v1",
    "LLM_API_KEY": "test-key",
    "LLM_MODEL": "llama3",
    "TTS_BASE_URL": "http://localhost:8003",
    "TTS_VOICE": "en_US-lessac-medium",
    "SYSTEM_PROMPT": "You are a helpful assistant.",
}


class TestValidateUrl:
    def test_valid_http(self):
        assert validate_url("http://localhost:8001/v1") is True

    def test_valid_https(self):
        assert validate_url("https://example.com/api") is True

    def test_missing_scheme(self):
        assert validate_url("localhost:8001") is False

    def test_missing_host(self):
        assert validate_url("http://") is False

    def test_empty_string(self):
        assert validate_url("") is False

    def test_ftp_scheme(self):
        assert validate_url("ftp://example.com") is False

    def test_just_text(self):
        assert validate_url("not-a-url") is False


class TestLoadConfig:
    def test_loads_required_values(self, monkeypatch):
        for key, val in REQUIRED_ENV.items():
            monkeypatch.setenv(key, val)

        config = load_config()
        assert config.stt_base_url == "http://localhost:8001/v1"
        assert config.llm_base_url == "http://localhost:8002/v1"
        assert config.llm_api_key == "test-key"
        assert config.llm_model == "llama3"
        assert config.tts_base_url == "http://localhost:8003"
        assert config.tts_voice == "en_US-lessac-medium"
        assert config.system_prompt == "You are a helpful assistant."

    def test_defaults_for_optional_values(self, monkeypatch):
        for key, val in REQUIRED_ENV.items():
            monkeypatch.setenv(key, val)

        config = load_config()
        assert config.stt_api_key == "not-needed"
        assert config.vad_confidence == 0.7
        assert config.vad_stop_secs == 0.2
        assert config.signaling_port == 7860
        assert config.session_idle_timeout == 300

    def test_overrides_optional_values(self, monkeypatch):
        for key, val in REQUIRED_ENV.items():
            monkeypatch.setenv(key, val)
        monkeypatch.setenv("STT_API_KEY", "my-stt-key")
        monkeypatch.setenv("VAD_CONFIDENCE", "0.9")
        monkeypatch.setenv("VAD_STOP_SECS", "0.5")
        monkeypatch.setenv("SIGNALING_PORT", "9000")
        monkeypatch.setenv("SESSION_IDLE_TIMEOUT", "600")

        config = load_config()
        assert config.stt_api_key == "my-stt-key"
        assert config.vad_confidence == 0.9
        assert config.vad_stop_secs == 0.5
        assert config.signaling_port == 9000
        assert config.session_idle_timeout == 600

    def test_raises_for_missing_required(self, monkeypatch):
        # Set only some required keys
        monkeypatch.setenv("STT_BASE_URL", "http://localhost:8001/v1")
        # Clear others to be safe
        for key in ["LLM_BASE_URL", "LLM_API_KEY", "LLM_MODEL", "TTS_BASE_URL", "TTS_VOICE", "SYSTEM_PROMPT"]:
            monkeypatch.delenv(key, raising=False)

        with pytest.raises(ValueError, match="LLM_BASE_URL"):
            load_config()

    def test_error_names_all_missing_keys(self, monkeypatch):
        for key in REQUIRED_ENV:
            monkeypatch.delenv(key, raising=False)

        with pytest.raises(ValueError) as exc_info:
            load_config()

        msg = str(exc_info.value)
        for key in REQUIRED_ENV:
            assert key in msg

    def test_raises_for_invalid_url(self, monkeypatch):
        env = dict(REQUIRED_ENV)
        env["STT_BASE_URL"] = "not-a-valid-url"
        for key, val in env.items():
            monkeypatch.setenv(key, val)

        with pytest.raises(ValueError, match="STT_BASE_URL"):
            load_config()
