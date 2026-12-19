"""Instagram Graph API-адаптер: публикация Reels.

Контракт: implements src.ports.social_publisher.SocialPublisher.
Флоу: POST /{ig_id}/media (media_type=REELS, video_url, caption,
is_ai_generated=true) -> POST /{ig_id}/media_publish.
"""

from __future__ import annotations

from typing import ClassVar

from src.domain.models import PublishPlatform
from src.ports.social_publisher import (
    SocialPublisher,
    SocialPublishOutcome,
    SocialPublishRequest,
)


class InstagramGraphAdapter(SocialPublisher):
    """Клиент Instagram Graph API (Business Account)."""

    name: ClassVar[str] = "instagram_graph"
    platform: ClassVar[PublishPlatform] = PublishPlatform.INSTAGRAM

    def __init__(
        self,
        access_token: str,
        business_account_id: str,
        api_version: str = "v21.0",
    ) -> None:
        self._access_token = access_token
        self._business_account_id = business_account_id
        self._api_version = api_version

    async def publish(self, request: SocialPublishRequest) -> SocialPublishOutcome:
        """Создать контейнер Reels и опубликовать его (is_ai_generated обязателен)."""
        raise NotImplementedError("Milestone: publisher")
