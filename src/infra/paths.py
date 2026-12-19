"""Единая точка правды о путях проекта (все пути — абсолютные).

Правило: медиа-артефакты в доменных моделях хранятся ОТНОСИТЕЛЬНЫМИ путями
(AssetRef.path); конвертацию в абсолютные делает только этот модуль.
"""

from __future__ import annotations

from pathlib import Path

ROOT_DIR: Path = Path(__file__).resolve().parent.parent.parent
CONFIG_DIR: Path = ROOT_DIR / "config"
PROMPTS_DIR: Path = ROOT_DIR / "prompts"
ASSETS_DIR: Path = ROOT_DIR / "assets"
STORAGE_DIR: Path = ROOT_DIR / "storage"
DB_DIR: Path = STORAGE_DIR / "db"
ARTIFACTS_DIR: Path = STORAGE_DIR / "artifacts"
RENDERS_DIR: Path = STORAGE_DIR / "renders"
LOGS_DIR: Path = ROOT_DIR / "logs"


def artifacts_dir_for(episode_id: str) -> Path:
    """Каталог артефактов эпизода: storage/artifacts/{episode_id}/."""
    return ARTIFACTS_DIR / episode_id


def resolve_asset_path(relative_path: str) -> Path:
    """Относительный путь AssetRef -> абсолютный (от корня проекта)."""
    return (ROOT_DIR / relative_path).resolve()


def ensure_runtime_dirs() -> None:
    """Создать runtime-каталоги (db, artifacts, renders, logs)."""
    for path in (DB_DIR, ARTIFACTS_DIR, RENDERS_DIR, LOGS_DIR):
        path.mkdir(parents=True, exist_ok=True)
