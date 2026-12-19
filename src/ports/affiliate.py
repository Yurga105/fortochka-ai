"""Порт: провайдер партнёрских офферов (CPA/CPS-сети + ручной MVP-пул).

Реализации: src/integrations/affiliate/* (admitad / epn / local_yaml / mock).
Единственная дверь, через которую фабрика узнаёт о пуле офферов и deeplink-ах.
"""

from __future__ import annotations

from typing import ClassVar, Protocol

from src.domain.models import AffiliateOffer


class AffiliateProvider(Protocol):
    """Контракт источника офферов: поиск пула + генерация трекинг-ссылок.

    Инварианты:
      - методы асинхронны; сетевые вызовы — только httpx из src/infra/http.py;
      - fetch идемпотентен и без side effects (синхронизация пула в БД —
        отдельный OfferSyncService, не провайдер);
      - sub_id обязателен и проставляется вызывающей стороной (= episode_id
        серии) — deeplink уникален для каждой серии, кэшировать его нельзя;
      - ошибка вендора конвертируется в исключение с контекстом.
    """

    name: ClassVar[str]

    async def fetch_active_offers(
        self, category: str | None = None
    ) -> list[AffiliateOffer]:
        """Вернуть активные офферы пула (опционально по категории)."""
        ...

    async def generate_deeplink(self, offer_id: str, target_url: str, sub_id: str) -> str:
        """Вернуть трекинг-ссылку на целевое действие с sub_id серии."""
        ...
