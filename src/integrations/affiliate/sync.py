"""Синхронизация пула офферов: провайдер -> БД (OfferRepository).

Вход: AffiliateProvider (из src/adapters/registry.py) + OfferRepository.
Выход: upsert каждого полученного оффера; sync возвращает число записей.
Инварианты:
  - идемпотентно: повторный sync перезаписывает те же строки offers;
  - трогает ТОЛЬКО таблицу offers (WorldState и эпизоды — не его дело);
  - вход вызова: CLI `sync-offers` (milestone persistence) и/или
    CLI `new-episode` перед созданием серии.
"""

from __future__ import annotations

from src.infra.db.repositories import OfferRepository
from src.ports.affiliate import AffiliateProvider


class OfferSyncService:
    """Периодический/ручной импорт пула офферов в БД."""

    def __init__(self, provider: AffiliateProvider, repository: OfferRepository) -> None:
        self._provider = provider
        self._repository = repository

    async def sync(self, category: str | None = None) -> int:
        """Забрать активные офферы у провайдера и upsert-нуть их в БД.

        Возвращает число обработанных офферов. Реализация — milestone
        persistence (репозитории и сессии БД).
        """
        raise NotImplementedError("Milestone: persistence")
