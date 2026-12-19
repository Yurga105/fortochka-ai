"""ORM-таблицы: episodes / offers / world_state / publish_log.

Payload-колонки хранят JSON-сериализованные Pydantic-модели из src.domain
(конвертация — в src/infra/db/repositories.py).
"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Базовый класс всех ORM-моделей."""


class EpisodeORM(Base):
    """Эпизоды сериала: payload = Episode.model_dump(mode='json')."""

    __tablename__ = "episodes"

    id: Mapped[str] = mapped_column(String(16), primary_key=True)
    number: Mapped[int]
    status: Mapped[str] = mapped_column(String(32), index=True)
    offer_id: Mapped[str | None]
    payload: Mapped[dict[str, object]] = mapped_column(JSON)
    error: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime]
    updated_at: Mapped[datetime]


class AffiliateOfferORM(Base):
    """Пул партнёрских офферов: payload = AffiliateOffer.model_dump()."""

    __tablename__ = "offers"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    status: Mapped[str] = mapped_column(String(16), index=True)
    payload: Mapped[dict[str, object]] = mapped_column(JSON)


class WorldStateORM(Base):
    """Синглтон состояния мира (id=1): payload = WorldState.model_dump()."""

    __tablename__ = "world_state"

    id: Mapped[int] = mapped_column(primary_key=True)
    payload: Mapped[dict[str, object]] = mapped_column(JSON)
    updated_at: Mapped[datetime]


class PublishLogORM(Base):
    """Факты публикаций: payload = PublishRecord.model_dump()."""

    __tablename__ = "publish_log"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    episode_id: Mapped[str] = mapped_column(String(16), index=True)
    platform: Mapped[str] = mapped_column(String(16))
    payload: Mapped[dict[str, object]] = mapped_column(JSON)
