"""EPN (ePN Affiliate) API: пул офферов + генерация deeplink (заглушка).

Контракт реализации (milestone: партнёрские сети):
  - fetch_active_offers: запрос каталога офферов (фильтр активных,
    опционально по category); авторизация Bearer EPN_ACCESS_TOKEN;
    конвертация DTO -> AffiliateOffer (source="epn", external_id=<offer_id>,
    tags — из категорий/cur вендора, promo_code — из доступных купонов);
  - generate_deeplink: короткая партнёрская ссылка с sub_id (= episode_id)
    через метод генерации ссылок EPN;
  - rate_limit_per_sec и timeout_sec — из config/providers/affiliate.yaml;
  - ретраи — tenacity; клиент — только src/infra/http.py (make_http_client).
"""

from __future__ import annotations

from typing import ClassVar

from src.domain.models import AffiliateOffer
from src.integrations.affiliate.base import BaseAffiliateProvider


class EpnProvider(BaseAffiliateProvider):
    """ePN CPA-сеть (реализация — milestone: партнёрские сети)."""

    name: ClassVar[str] = "epn"

    async def fetch_active_offers(self, category: str | None = None) -> list[AffiliateOffer]:
        """Активные офферы EPN -> AffiliateOffer (source="epn")."""
        raise NotImplementedError("Milestone: партнёрские сети")

    async def generate_deeplink(self, offer_id: str, target_url: str, sub_id: str) -> str:
        """Короткая ссылка EPN c sub_id=episode_id."""
        raise NotImplementedError("Milestone: партнёрские сети")
