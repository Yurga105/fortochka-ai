"""Mock-адаптер ImageGen: плейсхолдер-кадры с подписью сцены (dev/tests)."""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar

from src.ports.imagegen import ImageGenProvider, ImageGenRequest


class MockImageGenAdapter(ImageGenProvider):
    """Офлайн-заглушка ImageGen (PIL-заглушка 1080x1920, TODO)."""

    name: ClassVar[str] = "mock"

    async def generate_frame(self, request: ImageGenRequest, out_path: Path) -> Path:
        """Записать однотонный png-заглушку в out_path."""
        raise NotImplementedError("Milestone: media video")
