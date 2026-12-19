"""Порт: файловый хостинг с публичными URL (S3 / Cloudflare R2).

Instagram Graph API принимает только публичные URL видео — этот порт
отвечает за загрузку финального mp4 перед публикацией.
"""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Protocol

from pydantic import HttpUrl


class VideoHostProvider(Protocol):
    """Контракт хостинга: локальный mp4 -> публичный URL (TTL >= 24 часов).

    Реализации: src/adapters/hosting/* (s3_r2 / mock).
    """

    name: ClassVar[str]

    async def upload_video(self, local_path: Path, object_key: str) -> HttpUrl:
        """Загрузить mp4 в бакет и вернуть публичный URL."""
        ...
