"""Облачный ImageGen-адаптер (Flux и другие text-to-image API).

Контракт: implements src.ports.imagegen.ImageGenProvider.
Консистентность лица: референс прокидывается, если API поддерживает
image-to-image / character reference.
"""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar

from src.ports.imagegen import ImageGenProvider, ImageGenRequest


class CloudImageGenAdapter(ImageGenProvider):
    """HTTP-клиент облачного генератора изображений."""

    name: ClassVar[str] = "cloud"

    def __init__(self, api_key: str, base_url: str, model: str) -> None:
        self._api_key = api_key
        self._base_url = base_url
        self._model = model

    async def generate_frame(self, request: ImageGenRequest, out_path: Path) -> Path:
        """Сгенерировать кадр через REST API и сохранить в out_path."""
        raise NotImplementedError("Milestone: media video")
