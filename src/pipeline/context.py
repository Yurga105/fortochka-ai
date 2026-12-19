"""Контекст выполнения пайплайна для одного эпизода."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from src.adapters.registry import AdapterRegistry
from src.domain.models import Episode


@dataclass(slots=True)
class PipelineContext:
    """Всё, что доступно этапу: эпизод, пути артефактов, сервисы.

    Правила:
      - этапы НЕ ходят в БД напрямую (статус переводит runner);
      - внешние вызовы — только через ctx.registry;
      - артефакты пишутся в artifacts_dir (идемпотентно, с перезаписью).
    """

    episode: Episode
    artifacts_dir: Path
    registry: AdapterRegistry
    config: dict[str, Any] = field(default_factory=dict)
