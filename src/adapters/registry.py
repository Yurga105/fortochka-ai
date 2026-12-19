"""Реестр адаптеров: профиль из настроек -> инстанс, реализующий порт.

Правило: stages получают внешние зависимости ТОЛЬКО через этот реестр.
Добавление вендора = модуль в src/adapters/<family>/ или
src/integrations/<family>/ (партнёрские сети) + ветка здесь
+ строки в .env.example и config/providers/<family>.yaml.
"""

from __future__ import annotations

from typing import Any

from src.domain.models import PublishPlatform
from src.infra.settings import AppSettings, load_yaml_config
from src.integrations.affiliate.admitad_provider import AdmitadProvider
from src.integrations.affiliate.epn_provider import EpnProvider
from src.integrations.affiliate.local_yaml_provider import LocalYamlOfferProvider
from src.integrations.affiliate.mock_affiliate import MockAffiliateProvider
from src.ports.affiliate import AffiliateProvider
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

    def affiliate(self) -> AffiliateProvider:
        """Вернуть провайдер пула офферов по settings.affiliate_provider.

        Реализован сразу (MVP): local_yaml и mock — рабочие офлайн-провайдеры;
        admitad/epn — инстансы-заглушки (методы кидают NotImplementedError).
        Профиль берётся из config/providers/affiliate.yaml.
        """
        profiles: dict[str, Any] = (
            load_yaml_config("config/providers/affiliate.yaml").get("profiles", {})
        )
        profile: dict[str, Any] = dict(profiles.get(self._settings.affiliate_provider, {}))
        match self._settings.affiliate_provider:
            case "local_yaml":
                return LocalYamlOfferProvider(
                    offers_file=str(profile.get("offers_file", "config/offers.yaml")),
                )
            case "mock":
                return MockAffiliateProvider()
            case "admitad":
                return AdmitadProvider(
                    profile=profile,
                    api_key=self._settings.admitad_access_token,
                    base_url=self._settings.admitad_base_url,
                )
            case "epn":
                return EpnProvider(
                    profile=profile,
                    api_key=self._settings.epn_access_token,
                    base_url=self._settings.epn_base_url,
                )
            case _:
                raise ValueError(
                    f"unknown affiliate provider: {self._settings.affiliate_provider}"
                )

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
