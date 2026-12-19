"""Telegram Bot API-адаптер: пост-«прокладка» в канале с партнёрской ссылкой.

Контракт: implements src.ports.social_publisher.SocialPublisher.
Метод: POST https://api.telegram.org/bot{token}/sendMessage.
"""

from __future__ import annotations

from typing import ClassVar

from src.domain.models import PublishPlatform
from src.ports.social_publisher import (
    SocialPublisher,
    SocialPublishOutcome,
    SocialPublishRequest,
)


class TelegramBotAdapter(SocialPublisher):
    """Клиент Telegram Bot API (sendMessage в канал)."""

    name: ClassVar[str] = "telegram_bot"
    platform: ClassVar[PublishPlatform] = PublishPlatform.TELEGRAM

    def __init__(self, bot_token: str, channel_id: str, parse_mode: str = "HTML") -> None:
        self._bot_token = bot_token
        self._channel_id = channel_id
        self._parse_mode = parse_mode

    async def publish(self, request: SocialPublishRequest) -> SocialPublishOutcome:
        """Отправить пост в канал и вернуть message_id."""
        raise NotImplementedError("Milestone: publisher")
