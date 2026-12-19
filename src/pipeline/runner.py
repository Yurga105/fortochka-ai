"""Оркестратор: прогоняет эпизод по этапам согласно статусу (resume)."""

from __future__ import annotations

from src.adapters.registry import AdapterRegistry
from src.domain.models import Episode
from src.pipeline.context import PipelineContext


class PipelineRunner:
    """Двигает эпизод по state machine статусов, вызывая этапы по очереди.

    Правила:
      - runner выбирает первый этап, чей requires совпадает со статусом
        эпизода (это и есть resume: реран продолжает с места сбоя);
      - успешный run этапа -> episode.status = stage.produces + save в БД;
      - исключение на этапе -> episode.status = FAILED + episode.error.
    """

    def __init__(self, registry: AdapterRegistry) -> None:
        self._registry = registry

    async def run(self, episode: Episode) -> Episode:
        """Прогнать эпизод с текущего статуса до PUBLISHED или FAILED."""
        raise NotImplementedError("Milestone: pipeline runner")

    def _make_context(self, episode: Episode) -> PipelineContext:
        """Собрать контекст этапа (пути артефактов, реестр адаптеров)."""
        raise NotImplementedError("Milestone: pipeline runner")
