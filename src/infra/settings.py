"""Настройки приложения: .env через pydantic-settings (src/infra/settings.py).

Правила:
  - секреты и выбор провайдеров — ТОЛЬКО здесь (env, см. .env.example);
  - поведенческие параметры — в config/*.yaml (загрузка: load_yaml_config).
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

from src.infra.paths import ROOT_DIR


class AppSettings(BaseSettings):
    """Все переменные окружения приложения (значения по умолчанию = mock)."""

    model_config = SettingsConfigDict(
        env_file=str(ROOT_DIR / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Приложение -----------------------------------------------------------
    app_env: Literal["dev", "staging", "prod"] = "dev"
    log_level: str = "INFO"
    db_url: str = "sqlite+aiosqlite:///./storage/db/app.db"

    # --- LLM -------------------------------------------------------------------
    llm_provider: str = "mock"
    llm_model: str = "gpt-4o-mini"
    llm_temperature: float = 0.8
    openai_api_key: SecretStr | None = None
    openai_base_url: str | None = None
    groq_api_key: SecretStr | None = None
    ollama_base_url: str = "http://localhost:11434"

    # --- TTS -------------------------------------------------------------------
    tts_provider: str = "mock"
    edge_tts_voice: str = "ru-RU-DmitryNeural"
    elevenlabs_api_key: SecretStr | None = None
    elevenlabs_voice_id: str | None = None
    xtts_base_url: str | None = None

    # --- STT -------------------------------------------------------------------
    stt_provider: str = "mock"
    whisper_model: str = "small"

    # --- ImageGen / LipSync -----------------------------------------------------
    imagegen_provider: str = "mock"
    comfyui_base_url: str = "http://127.0.0.1:8188"
    comfyui_workflow_file: str | None = None
    cloud_imagegen_api_key: SecretStr | None = None
    cloud_imagegen_base_url: str | None = None
    lipsync_provider: str = "mock"
    musetalk_base_url: str | None = None
    wav2lip_base_url: str | None = None

    # --- S3 / R2 ------------------------------------------------------------------
    s3_endpoint_url: str | None = None
    s3_access_key_id: SecretStr | None = None
    s3_secret_access_key: SecretStr | None = None
    s3_bucket: str = "fortochka-renders"
    s3_region: str = "auto"
    s3_public_base_url: str | None = None

    # --- Instagram / Telegram -------------------------------------------------------
    ig_access_token: SecretStr | None = None
    ig_business_account_id: str | None = None
    ig_is_ai_generated: bool = True
    tg_bot_token: SecretStr | None = None
    tg_channel_id: str | None = None

    # --- Affiliate: пул партнёрских офферов ------------------------------------------
    affiliate_provider: str = "local_yaml"
    admitad_access_token: SecretStr | None = None
    admitad_base_url: str = "https://api.admitad.com"
    epn_access_token: SecretStr | None = None
    epn_base_url: str = "https://api.epn.bz"


@lru_cache
def get_settings() -> AppSettings:
    """Синглтон настроек (кэш на процесс)."""
    return AppSettings()


def load_yaml_config(relative_path: str) -> dict[str, Any]:
    """Прочитать YAML из config/ (поведенческие параметры провайдеров)."""
    path: Path = ROOT_DIR / relative_path
    with path.open(encoding="utf-8") as stream:
        return yaml.safe_load(stream) or {}
