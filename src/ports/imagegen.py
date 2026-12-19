"""Порт: генератор кадров сцены с зафиксированным лицом героя."""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar, Protocol

from pydantic import BaseModel, Field

from src.domain.models import Scene


class ImageGenRequest(BaseModel):
    """Запрос на кадр: сцена + референс лица (consistency lock).

    face_reference_dir — залоченные изображения героя из
    assets/character/reference/ (IPAdapter / character reference).
    """

    scene: Scene
    face_reference_dir: Path | None = Field(
        default=None, description="assets/character/reference/"
    )
    aspect_ratio: str = "9:16"
    seed: int | None = Field(default=None, description="фиксация seed повышает консистентность")


class ImageGenProvider(Protocol):
    """Контракт ImageGen: сцена -> png-кадр 1080x1920.

    Реализации: src/adapters/imagegen/* (comfyui / cloud / mock).
    """

    name: ClassVar[str]

    async def generate_frame(self, request: ImageGenRequest, out_path: Path) -> Path:
        """Сгенерировать кадр сцены и записать png в out_path."""
        ...
