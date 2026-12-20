"""Порт: TTS-провайдер (озвучка героя с залоченным голосом)."""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Protocol

from pydantic import BaseModel, Field

from src.domain.models import AssetRef, WordTiming


class TTSResult(BaseModel):
    """Результат синтеза одного блока речи."""

    audio: AssetRef
    voice_profile: str = Field(
        description="фактически использованный голос — для аудита консистентности"
    )
    duration_sec: float = Field(ge=0)


class TimedTTSResult(TTSResult):
    """TTS-результат с пословными таймингами (word boundaries синтеза).

    Тайминги — побочный продукт TTS (edge-tts); позволяют строить субтитры
    без отдельного STT-прогона, когда синтезатор отдаёт границы слов.
    """

    word_timings: list[WordTiming] = Field(default_factory=list)


class TTSProvider(Protocol):
    """Контракт TTS: text -> mp3/wav. Голос фиксируется character_bible.yaml (voice).

    Реализации: src/adapters/tts/* (edge / elevenlabs / xtts / mock).
    """

    name: ClassVar[str]

    async def synthesize(self, text: str, out_path: Path, voice_profile: str) -> TTSResult:
        """Синтезировать речь и записать wav в out_path."""
        ...
