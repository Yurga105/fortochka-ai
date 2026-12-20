"""CLI фабрики: управление эпизодами и пайплайном.

Команды (реализуются поэтапно в следующих milestone):
  fortochka check-env   — проверить ключи и доступность сервисов
  fortochka new-episode — создать эпизод и подобрать оффер
  fortochka run         — прогнать пайплайн эпизода до конца/до отказа
  fortochka retry       — повторить упавший этап эпизода
  fortochka publish     — опубликовать готовые серии
  fortochka web         — локальная витрина пилота (Reels-симулятор + пульт)
"""

from __future__ import annotations

import asyncio

import typer
import uvicorn

from src.web.app import create_app
from src.web.pilot import build_pilot

app = typer.Typer(no_args_is_help=True, help="AI Content Factory «Окно в 2026» — CLI фабрики.")


@app.command("check-env")
def check_env() -> None:
    """Проверить переменные окружения и доступность внешних сервисов."""
    raise NotImplementedError("Milestone: infra bootstrap — см. scripts/check_env.py")


@app.command("new-episode")
def new_episode(
    offer_id: str | None = typer.Option(default=None, help="Принудительный оффер"),
) -> None:
    """Создать новый эпизод (статус PLANNED) с подбором оффера."""
    raise NotImplementedError("Milestone: story engine")


@app.command("run")
def run(episode_id: str = typer.Argument(help="Идентификатор, напр. ep001")) -> None:
    """Прогнать пайплайн эпизода с его текущего статуса до published/failed."""
    raise NotImplementedError("Milestone: pipeline runner")


@app.command("retry")
def retry(episode_id: str = typer.Argument(help="Идентификатор, напр. ep001")) -> None:
    """Повторить упавший этап эпизода (resume с места сбоя)."""
    raise NotImplementedError("Milestone: pipeline runner")


@app.command("publish")
def publish(episode_id: str = typer.Argument(help="Идентификатор, напр. ep001")) -> None:
    """Опубликовать готовый (COMPOSED) эпизод в Instagram + Telegram."""
    raise NotImplementedError("Milestone: publisher")


@app.command("web")
def web(
    port: int = typer.Option(8000, help="Порт локальной витрины"),
    rebuild: bool = typer.Option(False, "--rebuild", help="Пересобрать пилот (озвучка заново)"),
) -> None:
    """Локальная витрина пилотной серии: http://127.0.0.1:8000."""
    asyncio.run(build_pilot(force=rebuild))
    uvicorn.run(create_app(), host="127.0.0.1", port=port)


if __name__ == "__main__":
    app()
