"""Admitad Affiliate API: пул кампаний + генерация deeplink (заглушка).

Контракт реализации (milestone: партнёрские сети):
  - fetch_active_offers: GET /advcampaigns/ (фильтр status=active,
    опционально по category); авторизация Bearer ADMITAD_ACCESS_TOKEN;
    конвертация DTO -> AffiliateOffer (source="admitad",
    external_id=<campaign_id>, tags — из категорий кампании, promo_code —
    из подключённых купонов);
  - generate_deeplink: ulp-склейка целевого URL с sub_id (= episode_id)
    либо метод /deeplink/ сети — по возможностям профиля;
  - rate_limit_per_sec и timeout_sec — из config/providers/affiliate.yaml;
  - ретраи — tenacity; клиент — только src/infra/http.py (make_http_client).
"""

from __future__ import annotations

from typing import ClassVar

from src.domain.models import AffiliateOffer
from src.integrations.affiliate.base import BaseAffiliateProvider


class AdmitadProvider(BaseAffiliateProvider):
    """Admitad CPA-сеть (реализация — milestone: партнёрские сети)."""

    name: ClassVar[str] = "admitad"

    async def fetch_active_offers(self, category: str | None = None) -> list[AffiliateOffer]:
        """Активные кампании Admitad -> AffiliateOffer (source="admitad")."""
        raise NotImplementedError("Milestone: партнёрские сети")

    async def generate_deeplink(self, offer_id: str, target_url: str, sub_id: str) -> str:
        """Deeplink Admitad c sub_id=episode_id (ulp-склейка или /deeplink/)."""
        raise NotImplementedError("Milestone: партнёрские сети")
