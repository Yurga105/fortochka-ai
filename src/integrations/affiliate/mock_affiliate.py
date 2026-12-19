"""Мок-провайдер пула офферов: детерминированные данные без сети (dev/tests).

Контракт: implements src.ports.affiliate.AffiliateProvider (через Base).
Возвращает один предопределённый оффер; deeplink = target_url + sub_id.
"""

from __future__ import annotations

from typing import ClassVar

from src.domain.models import AffiliateOffer
from src.integrations.affiliate.base import BaseAffiliateProvider

MOCK_OFFER_URL = "https://partner.example.com/offer?id=42"


class MockAffiliateProvider(BaseAffiliateProvider):
    """Офлайн-заглушка пула офферов."""

    name: ClassVar[str] = "mock"

    async def fetch_active_offers(self, category: str | None = None) -> list[AffiliateOffer]:
        """Вернуть один мок-оффер (category — честный фильтр)."""
        offer = self._mock_offer()
        if category is not None and offer.category != category:
            return []
        return [offer]

    async def generate_deeplink(self, offer_id: str, target_url: str, sub_id: str) -> str:
        """Трекинг-ссылка: target_url?sub_id=<episode_id> (или & при query)."""
        if not sub_id:
            raise ValueError("sub_id is required (episode_id)")
        separator = "&" if "?" in target_url else "?"
        return f"{target_url}{separator}sub_id={sub_id}"

    @staticmethod
    def _mock_offer() -> AffiliateOffer:
        return AffiliateOffer(
            id="mock-marketplace",
            name="Мок-маркетплейс",
            category="marketplace",
            tags=["marketplace"],
            utp="Мок-УТП: всё для проверки пайплайна без внешних сервисов",
            target_action="Оформить заказ по ссылке из описания",
            affiliate_url=MOCK_OFFER_URL,
            source="mock",
        )
