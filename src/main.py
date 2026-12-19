"""Точка входа: python -m src.main [команда] — делегирует в Typer-CLI (src/cli.py)."""

from __future__ import annotations

from src.cli import app


def main() -> None:
    """Запустить CLI-приложение фабрики."""
    app()


if __name__ == "__main__":
    main()
