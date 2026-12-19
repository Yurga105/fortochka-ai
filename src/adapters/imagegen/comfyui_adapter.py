"""ComfyUI-адаптер ImageGen: локальная генерация кадров по workflow-шаблону.

Контракт: implements src.ports.imagegen.ImageGenProvider.
Консистентность лица: workflow использует IPAdapter + референсы из
assets/character/reference/ (см. config/providers/imagegen.yaml).
"""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar

from src.ports.imagegen import ImageGenProvider, ImageGenRequest


class ComfyUIImageGenAdapter(ImageGenProvider):
    """Клиент ComfyUI API (/prompt + /history + /view)."""

    name: ClassVar[str] = "comfyui"

    def __init__(self, base_url: str, workflow_template: Path) -> None:
        self._base_url = base_url
        self._workflow_template = workflow_template

    async def generate_frame(self, request: ImageGenRequest, out_path: Path) -> Path:
        """Поставить workflow в очередь ComfyUI и забрать png-результат."""
        raise NotImplementedError("Milestone: media video")
