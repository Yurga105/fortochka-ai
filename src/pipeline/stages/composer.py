"""Этап 4 — Composer: сборка финального mp4 через FFmpeg.

Вход: Episode(status=VIDEO_READY) со scenes[].clip_ref.
Выход: Episode(status=COMPOSED): final_render (mp4 1080x1920, 20-30 сек).
Операции: склейка сцен 90-е -> 2026 -> 90-е, VHS-грейдинг (visual_style.yaml),
burn-in динамических субтитров, UI-оверлей счётчика копилки.
Утилиты: src/infra/ffmpeg.py.
"""

from __future__ import annotations

from typing import ClassVar

from src.domain.models import EpisodeStatus
from src.pipeline.context import PipelineContext
from src.pipeline.stages.base import Stage


class ComposerStage(Stage):
    """Финальный монтаж вертикального рила."""

    name: ClassVar[str] = "composer"
    requires: ClassVar[EpisodeStatus] = EpisodeStatus.VIDEO_READY
    produces: ClassVar[EpisodeStatus] = EpisodeStatus.COMPOSED

    async def run(self, ctx: PipelineContext) -> None:
        """Склеить клипы, наложить стиль/субтитры/оверлей, сохранить mp4."""
        raise NotImplementedError("Milestone: composer")
