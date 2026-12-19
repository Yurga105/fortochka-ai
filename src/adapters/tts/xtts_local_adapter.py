"""Локальный XTTS/F5-TTS-адаптер: HTTP-сервер рядом с GPU.

Контракт: implements src.ports.tts.TTSProvider.
Клонирование голоса по референсу assets/character/voice/reference.wav.
"""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar

from src.ports.tts import TTSProvider, TTSResult


class XTTSTTSAdapter(TTSProvider):
    """HTTP-клиент локального TTS-сервера (XTTS / F5-TTS)."""

    name: ClassVar[str] = "xtts"

    def __init__(self, base_url: str, speaker_wav: Path, language: str = "ru") -> None:
        self._base_url = base_url
        self._speaker_wav = speaker_wav
        self._language = language

    async def synthesize(self, text: str, out_path: Path, voice_profile: str) -> TTSResult:
        """Синтезировать аудио с клонированием голоса по speaker_wav."""
        raise NotImplementedError("Milestone: media audio")
