"""Локальный Whisper-адаптер: faster-whisper с word_timestamps.

Контракт: implements src.ports.stt.SubtitleTimingsProvider.
Extra-зависимость: pip install -e .[local]
"""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar

from src.domain.models import WordTiming
from src.ports.stt import SubtitleTimingsProvider


class WhisperLocalSTTAdapter(SubtitleTimingsProvider):
    """Офлайн-транскрипция аудио в пословные тайминги."""

    name: ClassVar[str] = "whisper_local"

    def __init__(self, model: str = "small", language: str = "ru") -> None:
        self._model = model
        self._language = language

    async def transcribe_timings(self, audio_path: Path, expected_text: str) -> list[WordTiming]:
        """Прогнать faster-whisper и выровнять слова с expected_text."""
        raise NotImplementedError("Milestone: media audio")
