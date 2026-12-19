"""Этап 2 — Audio: TTS-озвучка + пословные тайминги субтитров.

Вход: Episode(status=SCRIPTED) со scenes[].voiceover_text.
Выход: Episode(status=AUDIO_READY): audio_track + subtitles (srt/ass),
word_timings в каждой сцене. Голос героя залочен в character_bible.yaml.
Провайдеры: TTS (edge/elevenlabs/xtts/mock), STT (whisper/mock).
"""

from __future__ import annotations

from typing import ClassVar

from src.domain.models import EpisodeStatus
from src.pipeline.context import PipelineContext
from src.pipeline.stages.base import Stage


class MediaAudioStage(Stage):
    """Синтез речи единого голоса и тайминги субтитров."""

    name: ClassVar[str] = "media_audio"
    requires: ClassVar[EpisodeStatus] = EpisodeStatus.SCRIPTED
    produces: ClassVar[EpisodeStatus] = EpisodeStatus.AUDIO_READY

    async def run(self, ctx: PipelineContext) -> None:
        """Озвучить сценарий, собрать тайминги, записать srt/ass."""
        raise NotImplementedError("Milestone: media audio")
