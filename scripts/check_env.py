"""Проверка окружения: ключи в .env, доступность внешних сервисов.

Запуск: python scripts/check_env.py
Логика (milestone: infra bootstrap): таблица «переменная -> статус»,
ping ComfyUI/Ollama/XTTS/MuseTalk, валидация путей ассетов героя.
"""

from __future__ import annotations


def main() -> None:
    """Проверить .env и доступность провайдеров; exit code != 0 при проблемах."""
    raise NotImplementedError("Milestone: infra bootstrap")


if __name__ == "__main__":
    main()
