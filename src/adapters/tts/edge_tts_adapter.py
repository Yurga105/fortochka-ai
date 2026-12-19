"""Edge-TTS-адаптер: бесплатный облачный синтез (Microsoft).

Контракт: implements src.ports.tts.TTSProvider.
Голос героя: ru-RU-DmitryNeural — залочен в config/character_bible.yaml.
"""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar

from src.ports.tts import TTSProvider, TTSResult


class EdgeTTSAdapter(TTSProvider):
    """Обёртка над пакетом edge-tts (Communicate + SubMaker)."""

    name: ClassVar[str] = "edge"

    def __init__(self, voice: str = "ru-RU-DmitryNeural", rate: str = "+0%") -> None:
        self._voice = voice
        self._rate = rate

    async def synthesize(self, text: str, out_path: Path, voice_profile: str) -> TTSResult:
        """Синтезировать mp3/wav и вернуть AssetRef + метаданные голоса."""
        raise NotImplementedError("Milestone: media audio")
