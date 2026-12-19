"""Mock-адаптер STT: равномерные тайминги по словам (dev/tests)."""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar

from src.domain.models import WordTiming
from src.ports.stt import SubtitleTimingsProvider


class MockSTTAdapter(SubtitleTimingsProvider):
    """Офлайн-заглушка STT."""

    name: ClassVar[str] = "mock"

    async def transcribe_timings(self, audio_path: Path, expected_text: str) -> list[WordTiming]:
        """Раскидать expected_text по длительности аудио поровну (TODO)."""
        raise NotImplementedError("Milestone: media audio")
