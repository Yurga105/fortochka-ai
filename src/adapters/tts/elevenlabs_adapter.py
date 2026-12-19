"""ElevenLabs-адаптер TTS: премиум-голоса, платный API.

Контракт: implements src.ports.tts.TTSProvider.
Голос фиксируется voice_id из .env (ELEVENLABS_VOICE_ID).
"""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar

from src.ports.tts import TTSProvider, TTSResult


class ElevenLabsTTSAdapter(TTSProvider):
    """HTTP-клиент ElevenLabs (v1/text-to-speech/{voice_id})."""

    name: ClassVar[str] = "elevenlabs"

    def __init__(self, api_key: str, voice_id: str, model: str = "eleven_multilingual_v2") -> None:
        self._api_key = api_key
        self._voice_id = voice_id
        self._model = model

    async def synthesize(self, text: str, out_path: Path, voice_profile: str) -> TTSResult:
        """Синтезировать аудио через REST API ElevenLabs."""
        raise NotImplementedError("Milestone: media audio")
