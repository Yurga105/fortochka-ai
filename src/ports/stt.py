"""Порт: STT-провайдер пословных таймингов субтитров."""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Protocol

from src.domain.models import WordTiming


class SubtitleTimingsProvider(Protocol):
    """Контракт STT: wav -> list[WordTiming] (пословные тайминги).

    Реализации: src/adapters/stt/* (whisper_local / mock).
    """

    name: ClassVar[str]

    async def transcribe_timings(
        self, audio_path: Path, expected_text: str
    ) -> list[WordTiming]:
        """Вернуть тайминги слов; expected_text помогает выровнять гипотезы."""
        ...
