"""Mock-адаптер TTS: тишина заданной длительности, без сети (dev/tests)."""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar

from src.ports.tts import TTSProvider, TTSResult


class MockTTSAdapter(TTSProvider):
    """Офлайн-заглушка TTS."""

    name: ClassVar[str] = "mock"

    async def synthesize(self, text: str, out_path: Path, voice_profile: str) -> TTSResult:
        """Записать пустой wav (TODO: длительность по числу слов)."""
        raise NotImplementedError("Milestone: media audio")
