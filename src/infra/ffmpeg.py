"""Обёртки над ffmpeg-python: сборка 9:16, VHS-фильтр, burn-in субтитров.

Поиск бинаря: PATH -> imageio_ffmpeg.get_ffmpeg_exe() (extra `local`).
Использует config/visual_style.yaml. Потребитель — этап composer.
"""

from __future__ import annotations

from pathlib import Path

from src.domain.models import AssetRef


def resolve_ffmpeg_binary() -> str:
    """Найти исполняемый файл ffmpeg (PATH, затем imageio-ffmpeg)."""
    raise NotImplementedError("Milestone: composer")


def build_vhs_filter(strength: int = 18) -> str:
    """Собрать filter_complex ретро-VHS грейдинга (зерно + хрома-сдвиг)."""
    raise NotImplementedError("Milestone: composer")


def compose_reel(scene_clips: list[AssetRef], subtitles: AssetRef, out_path: Path) -> Path:
    """Склеить финальный mp4 1080x1920 с субтитрами и оверлеями."""
    raise NotImplementedError("Milestone: composer")
