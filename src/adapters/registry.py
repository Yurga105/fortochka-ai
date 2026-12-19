"""Реестр адаптеров: профиль из настроек -> инстанс, реализующий порт.

Правило: stages получают внешние зависимости ТОЛЬКО через этот реестр.
Добавление вендора = модуль в src/adapters/<family>/ + ветка здесь
+ строки в .env.example и config/providers/<family>.yaml.
"""

from __future__ import annotations

from src.domain.models import PublishPlatform
from src.infra.settings import AppSettings
from src.ports.imagegen import ImageGenProvider
from src.ports.lipsync import LipSyncProvider
from src.ports.llm import LLMProvider
from src.ports.social_publisher import SocialPublisher
from src.ports.stt import SubtitleTimingsProvider
from src.ports.tts import TTSProvider
from src.ports.video_host import VideoHostProvider


class AdapterRegistry:
    """Фабрика провайдеров по строковым профилям из .env (LLM_PROVIDER=...)."""

    def __init__(self, settings: AppSettings) -> None:
        self._settings = settings

    def llm(self) -> LLMProvider:
        """Вернуть адаптер LLM по settings.llm_provider (TODO: словарь профилей)."""
        raise NotImplementedError("Milestone: story engine")

    def tts(self) -> TTSProvider:
        """Вернуть адаптер TTS по settings.tts_provider."""
        raise NotImplementedError("Milestone: media audio")

    def stt(self) -> SubtitleTimingsProvider:
        """Вернуть адаптер STT по settings.stt_provider."""
        raise NotImplementedError("Milestone: media audio")

    def imagegen(self) -> ImageGenProvider:
        """Вернуть адаптер ImageGen по settings.imagegen_provider."""
        raise NotImplementedError("Milestone: media video")

    def lipsync(self) -> LipSyncProvider:
        """Вернуть адаптер LipSync по settings.lipsync_provider."""
        raise NotImplementedError("Milestone: media video")

    def video_host(self) -> VideoHostProvider:
        """Вернуть адаптер файлового хостинга (S3/R2) по настройкам."""
        raise NotImplementedError("Milestone: publisher")

    def social(self, platform: PublishPlatform) -> SocialPublisher:
        """Вернуть издателя для платформы (instagram / telegram)."""
        raise NotImplementedError("Milestone: publisher")
