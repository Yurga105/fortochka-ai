"""Порт: lip-sync персонажа под готовую аудиодорожку."""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Protocol


class LipSyncProvider(Protocol):
    """Контракт: (кадр/клип, wav) -> говорящий видеоклип.

    Реализации: src/adapters/lipsync/* (musetalk / wav2lip / mock).
    """

    name: ClassVar[str]

    async def lip_sync(self, frame_or_clip_path: Path, audio_path: Path, out_path: Path) -> Path:
        """Вернуть путь к видео (mp4) с синхронизированными губами."""
        ...
