"""Порт: публикация серии в соцсети (Instagram Reels + Telegram)."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import ClassVar, Protocol

from pydantic import BaseModel, Field, HttpUrl

from src.domain.models import PublishPlatform


class SocialPublishRequest(BaseModel):
    """Единый запрос публикации; платформенно-специфичные поля опциональны."""

    platform: PublishPlatform
    episode_id: str = Field(min_length=1)
    caption: str = Field(min_length=1)
    hashtags: list[str] = Field(default_factory=list)
    video_public_url: HttpUrl | None = Field(
        default=None, description="обязателен для Instagram Reels"
    )
    affiliate_url: HttpUrl | None = Field(default=None, description="ссылка «прокладки»")
    is_ai_generated: bool = True


class SocialPublishOutcome(BaseModel):
    """Результат публикации для таблицы publish_log."""

    platform: PublishPlatform
    episode_id: str
    external_id: str | None = None
    public_url: HttpUrl | None = None
    published_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class SocialPublisher(Protocol):
    """Контракт публикации. Instagram: обязательный флаг is_ai_generated=true.

    Реализации: src/adapters/social/* (instagram_graph / telegram_bot / mock).
    """

    name: ClassVar[str]
    platform: ClassVar[PublishPlatform]

    async def publish(self, request: SocialPublishRequest) -> SocialPublishOutcome:
        """Опубликовать контент и вернуть факт публикации."""
        ...
