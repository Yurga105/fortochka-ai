"""Веб-витрина пилота: симулятор Instagram Reels 9:16 + пульт управления.

Вход: PilotBuild (storage/artifacts/ep001/story_engine/script.json; при
отсутствии собирается в lifespan — с реальной озвучкой edge-tts).
Выход: GET / — HTML (Jinja2); GET /api/health; GET /api/episode/{id} — JSON
(эпизод + audio_url сцен); POST /api/episode/{id}/rebuild — пересборка
с новой озвучкой. Static: /static, /media (артефакты), /assets (фото героя).
Инварианты:
  - только локальный запуск (127.0.0.1) — инструмент владельца, не продакшен;
  - TTS-сеть не в GET-пути страницы: сборка в lifespan и в rebuild;
  - недоступный edge-tts не роняет приложение — баннер ошибки в интерфейсе.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any, Protocol

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from loguru import logger

from src.infra.paths import ARTIFACTS_DIR, ASSETS_DIR, ROOT_DIR
from src.infra.settings import load_yaml_config
from src.web.pilot import PilotBuild, build_pilot

_WEB_DIR = Path(__file__).resolve().parent
_BIBLE_FILE = "config/character_bible.yaml"
_ARTIFACTS_PREFIX = "storage/artifacts/"


class PilotLoader(Protocol):
    """Загрузчик пилота (инъекция для тестов без сети)."""

    async def __call__(self, force: bool) -> PilotBuild: ...


async def _default_loader(force: bool) -> PilotBuild:
    return await build_pilot(force=force)


def create_app(loader: PilotLoader | None = None) -> FastAPI:
    """Собрать FastAPI-приложение витрины."""
    load_pilot = loader or _default_loader
    templates = Jinja2Templates(directory=_WEB_DIR / "templates")

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        try:
            app.state.pilot = await load_pilot(force=False)
            app.state.pilot_error = None
        except Exception as error:  # витрина должна жить даже без сети
            logger.exception("Pilot: сборка не удалась")
            app.state.pilot = None
            app.state.pilot_error = str(error)
        yield

    app = FastAPI(title="Окно в 2026 — витрина пилота", lifespan=lifespan)

    def payload(build: PilotBuild) -> dict[str, Any]:
        data: dict[str, Any] = build.model_dump(mode="json")
        for scene_audio in data["scene_audio"]:
            scene_audio["audio_url"] = "/media/" + scene_audio["audio_path"].removeprefix(
                _ARTIFACTS_PREFIX
            )
        avatar_rel = build.reference_image
        data["avatar_url"] = (
            "/assets/" + avatar_rel.removeprefix("assets/")
            if (ROOT_DIR / avatar_rel).is_file()
            else None
        )
        data["script_json_url"] = f"/media/{build.episode.id}/story_engine/script.json"
        return data

    @app.get("/api/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/api/episode/{episode_id}")
    async def episode_api(episode_id: str) -> dict[str, Any]:
        build: PilotBuild | None = getattr(app.state, "pilot", None)
        if build is None or build.episode.id != episode_id:
            raise HTTPException(status_code=404, detail=f"episode '{episode_id}' not built")
        return payload(build)

    @app.post("/api/episode/{episode_id}/rebuild")
    async def rebuild(episode_id: str) -> dict[str, Any]:
        try:
            fresh = await load_pilot(force=True)
        except Exception as error:
            logger.exception("Pilot: пересборка не удалась")
            raise HTTPException(status_code=502, detail=str(error)) from error
        app.state.pilot = fresh
        app.state.pilot_error = None
        return payload(fresh)

    @app.get("/", response_class=HTMLResponse)
    async def index(request: Request) -> HTMLResponse:
        build: PilotBuild | None = getattr(app.state, "pilot", None)
        return templates.TemplateResponse(
            request=request,
            name="episode.html",
            context={
                "bible": load_yaml_config(_BIBLE_FILE),
                "pilot": payload(build) if build else None,
                "error": getattr(app.state, "pilot_error", None),
            },
        )

    app.mount("/static", StaticFiles(directory=_WEB_DIR / "static"), name="static")
    app.mount("/media", StaticFiles(directory=ARTIFACTS_DIR, check_dir=False), name="media")
    app.mount("/assets", StaticFiles(directory=ASSETS_DIR), name="assets")
    return app
