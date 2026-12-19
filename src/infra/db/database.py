"""SQLAlchemy 2.0 (async) engine + session factory + init_db."""

from __future__ import annotations

from pathlib import Path

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from src.infra.db.orm import Base
from src.infra.paths import DB_DIR
from src.infra.settings import AppSettings


def create_engine(settings: AppSettings) -> AsyncEngine:
    """Создать async engine по settings.db_url (sqlite+aiosqlite)."""
    return create_async_engine(settings.db_url, echo=False)


def create_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    """Создать фабрику сессий (expire_on_commit=False для Pydantic-снапшотов)."""
    return async_sessionmaker(engine, expire_on_commit=False)


async def init_db(engine: AsyncEngine) -> None:
    """Создать таблицы (каталог storage/db должен существовать)."""
    DB_DIR.mkdir(parents=True, exist_ok=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


def db_file_path() -> Path:
    """Путь к файлу SQLite (для диагностики и backup)."""
    return DB_DIR / "app.db"
