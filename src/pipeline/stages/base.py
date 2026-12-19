"""Базовый контракт этапа пайплайна (Stage)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import ClassVar

from src.domain.models import EpisodeStatus
from src.pipeline.context import PipelineContext


class Stage(ABC):
    """Этап пайплайна: name / requires / produces / run.

    Инварианты:
      - run идемпотентен: повторный запуск перезаписывает артефакты,
        не ломая результаты предыдущих этапов;
      - статус эпизода переводит ТОЛЬКО runner (по produces);
      - сетевые вызовы — только через адаптеры из ctx.registry.
    """

    name: ClassVar[str]
    requires: ClassVar[EpisodeStatus]
    produces: ClassVar[EpisodeStatus]

    @abstractmethod
    async def run(self, ctx: PipelineContext) -> None:
        """Выполнить этап для ctx.episode; исключение = статус FAILED."""
