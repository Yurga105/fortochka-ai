"""S3 / Cloudflare R2-адаптер: загрузка mp4 с публичным URL.

Контракт: implements src.ports.video_host.VideoHostProvider.
Instagram Graph API требует публично доступный URL видео.
"""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar

from pydantic import HttpUrl

from src.ports.video_host import VideoHostProvider


class S3R2HostAdapter(VideoHostProvider):
    """boto3-клиент S3-совместимого хранилища (R2 / Yandex / MinIO)."""

    name: ClassVar[str] = "s3_r2"

    def __init__(
        self,
        endpoint_url: str,
        access_key_id: str,
        secret_access_key: str,
        bucket: str,
        public_base_url: str,
        region: str = "auto",
    ) -> None:
        self._endpoint_url = endpoint_url
        self._access_key_id = access_key_id
        self._secret_access_key = secret_access_key
        self._bucket = bucket
        self._public_base_url = public_base_url
        self._region = region

    async def upload_video(self, local_path: Path, object_key: str) -> HttpUrl:
        """Загрузить mp4 (put_object) и вернуть публичный URL."""
        raise NotImplementedError("Milestone: publisher")
