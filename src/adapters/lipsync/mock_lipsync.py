"""Mock-адаптер lip-sync: кадр оборачивается в статичное видео (dev/tests)."""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar

from src.ports.lipsync import LipSyncProvider


class MockLipSyncAdapter(LipSyncProvider):
    """Офлайн-заглушка lip-sync."""

    name: ClassVar[str] = "mock"

    async def lip_sync(self, frame_or_clip_path: Path, audio_path: Path, out_path: Path) -> Path:
        """Собрать статичный mp4 из кадра + аудио (TODO: через ffmpeg)."""
        raise NotImplementedError("Milestone: media video")
