"""Репозитории: конвертация ORM <-> Pydantic. Вся работа с БД — только здесь.

Правило: stages и adapters НЕ открывают сессии — только через эти классы.
"""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from src.domain.models import AffiliateOffer, Episode, PublishRecord, WorldState


class EpisodeRepository:
    """CRUD эпизодов + перевод статусов."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, episode_id: str) -> Episode | None:
        """Загрузить эпизод по id (payload -> Episode)."""
        raise NotImplementedError("Milestone: persistence")

    async def save(self, episode: Episode) -> None:
        """Сохранить/обновить эпизод (upsert по id)."""
        raise NotImplementedError("Milestone: persistence")

    async def list_by_status(self, status: str) -> list[Episode]:
        """Эпизоды в заданном статусе (для resume и расписания)."""
        raise NotImplementedError("Milestone: persistence")


class OfferRepository:
    """CRUD пула партнёрских офферов."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_active(self, limit: int = 10) -> list[AffiliateOffer]:
        """Активные офферы для подбора в новую серию."""
        raise NotImplementedError("Milestone: persistence")

    async def save(self, offer: AffiliateOffer) -> None:
        """Сохранить/обновить оффер."""
        raise NotImplementedError("Milestone: persistence")


class WorldStateRepository:
    """Синглтон состояния мира (копилка, арка, memory)."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def load(self) -> WorldState:
        """Прочитать WorldState (создать дефолт при первом запуске)."""
        raise NotImplementedError("Milestone: persistence")

    async def save(self, state: WorldState) -> None:
        """Сохранить состояние мира."""
        raise NotImplementedError("Milestone: persistence")


class PublishLogRepository:
    """Журнал фактов публикаций."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def append(self, record: PublishRecord) -> None:
        """Добавить запись о публикации."""
        raise NotImplementedError("Milestone: persistence")
