"""Этап 3 — Video: кадры с залоченным лицом + lip-sync.

Вход: Episode(status=AUDIO_READY) с audio_track и scenes[].visual_prompt.
Выход: Episode(status=VIDEO_READY): image_ref + clip_ref в каждой сцене.
Провайдеры: ImageGen (comfyui/cloud/mock), LipSync (musetalk/wav2lip/mock).
Референсы лица: assets/character/reference/ (IPAdapter).
"""

from __future__ import annotations

from typing import ClassVar

from src.domain.models import EpisodeStatus
from src.pipeline.context import PipelineContext
from src.pipeline.stages.base import Stage


class MediaVideoStage(Stage):
    """Генерация консистентных кадров и говорящих клипов."""

    name: ClassVar[str] = "media_video"
    requires: ClassVar[EpisodeStatus] = EpisodeStatus.AUDIO_READY
    produces: ClassVar[EpisodeStatus] = EpisodeStatus.VIDEO_READY

    async def run(self, ctx: PipelineContext) -> None:
        """Для каждой сцены: кадр -> lip-sync под аудиодорожку."""
        raise NotImplementedError("Milestone: media video")
