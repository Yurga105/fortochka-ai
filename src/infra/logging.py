"""Настройка loguru: цветная консоль + файл logs/run_<timestamp>.log.

Правило: логи в коде — только `from loguru import logger`; print() запрещён
(линтер ruff, правило T20).
"""

from __future__ import annotations

import sys

from loguru import logger

from src.infra.paths import LOGS_DIR

_LOG_FORMAT = (
    "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
    "<level>{level: <8}</level> | "
    "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
    "<level>{message}</level>"
)


def configure_logging(level: str = "INFO") -> None:
    """Инициализировать логгер. Вызывать один раз на старте приложения."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    logger.remove()
    logger.add(sys.stderr, level=level.upper(), format=_LOG_FORMAT)
    logger.add(
        LOGS_DIR / "run_{time:YYYY-MM-DD_HH-mm-ss}.log",
        level="DEBUG",
        format=_LOG_FORMAT,
        rotation="50 MB",
        retention="14 days",
        encoding="utf-8",
    )
