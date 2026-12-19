"""MuseTalk-адаптер lip-sync: локальный HTTP-сервис около GPU.

Контракт: implements src.ports.lipsync.LipSyncProvider.
"""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar

from src.ports.lipsync import LipSyncProvider


class MuseTalkLipSyncAdapter(LipSyncProvider):
    """Клиент MuseTalk-сервера: (кадр, wav) -> говорящий клип."""

    name: ClassVar[str] = "musetalk"

    def __init__(self, base_url: str, fps: int = 25) -> None:
        self._base_url = base_url
        self._fps = fps

    async def lip_sync(self, frame_or_clip_path: Path, audio_path: Path, out_path: Path) -> Path:
        """Отправить кадр+аудио в MuseTalk и забрать mp4."""
        raise NotImplementedError("Milestone: media video")
