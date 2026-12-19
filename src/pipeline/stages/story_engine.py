"""Этап 1 — Story Engine: контекст + оффер -> структурированный сценарий.

Вход: Episode(status=PLANNED) + WorldState + AffiliateOffer (из БД).
Выход: Episode(status=SCRIPTED): scenes + caption; артефакт script.json.
Провайдеры: LLM (src.ports.llm), промпты: prompts/episode_script.md.
"""

from __future__ import annotations

from typing import ClassVar

from src.domain.models import EpisodeStatus
from src.pipeline.context import PipelineContext
from src.pipeline.stages.base import Stage


class StoryEngineStage(Stage):
    """Генерация сценария серии с учётом сюжетной памяти и копилки."""

    name: ClassVar[str] = "story_engine"
    requires: ClassVar[EpisodeStatus] = EpisodeStatus.PLANNED
    produces: ClassVar[EpisodeStatus] = EpisodeStatus.SCRIPTED

    async def run(self, ctx: PipelineContext) -> None:
        """Собрать промпты, вызвать LLM, провалидировать Episode-схему."""
        raise NotImplementedError("Milestone: story engine")
