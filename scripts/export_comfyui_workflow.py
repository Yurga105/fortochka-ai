"""Экспорт workflow из ComfyUI в API-формат (JSON) для imagegen-адаптера.

Запуск: python scripts/export_comfyui_workflow.py --url http://127.0.0.1:8188
Механика: ComfyUI сохраняет последний прогнанный workflow в API-формате
(/history) — скрипт выгружает его в config/comfyui/character_scene.json.
"""

from __future__ import annotations


def main() -> None:
    """Выгрузить текущий workflow ComfyUI в API-JSON (TODO)."""
    raise NotImplementedError("Milestone: media video")


if __name__ == "__main__":
    main()
