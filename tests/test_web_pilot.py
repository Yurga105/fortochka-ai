"""Тесты пилотной серии: библия, промпт, сборка (фейковый TTS), веб-витрина.

Сеть не требуется: edge-tts подменяется детерминированным дублёром,
артефакты пишутся в изолированный storage/artifacts/test_pilot_ep001.
"""

from __future__ import annotations

import asyncio
import shutil
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from jinja2 import Environment, StrictUndefined

from src.domain.models import AssetKind, AssetRef, EpisodeStatus, SceneType, WordTiming
from src.infra.paths import PROMPTS_DIR, ROOT_DIR, resolve_asset_path
from src.infra.settings import load_yaml_config
from src.ports.tts import TimedTTSResult
from src.web import pilot as pilot_module
from src.web.app import create_app
from src.web.pilot import PILOT_EPISODE_ID, PilotBuild, build_pilot

_FAKE_DURATIONS = [3.0, 4.0, 3.0, 6.0, 4.5, 4.0]  # сумма 24.5 — в границах Reels


class _FakeTTS:
    """Дублёр EdgeTTSAdapter: тихий файл, фиксированные длительности и тайминги."""

    def __init__(self) -> None:
        self.calls = 0

    async def synthesize_detailed(self, text: str, out_path: Path, voice_profile: str):
        duration = _FAKE_DURATIONS[self.calls]
        self.calls += 1
        words = text.split()
        step = duration / max(len(words), 1)
        timings = [
            WordTiming(word=word, start=round(i * step, 3), end=round((i + 1) * step, 3))
            for i, word in enumerate(words)
        ]
        relative = await asyncio.to_thread(_write_silent, out_path)
        audio = AssetRef(kind=AssetKind.AUDIO, path=relative, duration_sec=duration)
        return TimedTTSResult(
            audio=audio,
            voice_profile=voice_profile,
            duration_sec=duration,
            word_timings=timings,
        )


def _write_silent(out_path: Path) -> str:
    """Синхронная запись тихого файла (только через to_thread); путь относительный."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(b"")
    return out_path.resolve().relative_to(ROOT_DIR).as_posix()


@pytest.fixture
def bible() -> dict[str, Any]:
    return load_yaml_config("config/character_bible.yaml")


@pytest.fixture
def pilot_artifacts(monkeypatch: pytest.MonkeyPatch) -> str:
    """Изолировать артефакты пилота от реальной озвучки ep001."""
    rel = "storage/artifacts/test_pilot_ep001"
    shutil.rmtree(resolve_asset_path(rel), ignore_errors=True)
    monkeypatch.setattr(pilot_module, "_ARTIFACTS_REL", rel)
    yield rel
    shutil.rmtree(resolve_asset_path(rel), ignore_errors=True)


def test_bible_new_hero_and_locks(bible: dict[str, Any]) -> None:
    assert bible["character"]["name"] == "Лёха Снегерьков"
    assert bible["voice"]["edge_tts_voice"] == "ru-RU-DmitryNeural"
    locks = bible["consistency_locks"]
    assert locks["voice_profile"] == "ru-RU-DmitryNeural"
    assert locks["face_reference"] == "assets/character/avatar_ref.jpg"
    assert len(bible["character"]["personality"]["catchphrases"]) == 5
    # эталонное фото реально лежит в репозитории
    assert (ROOT_DIR / bible["visual_identity"]["reference_image"]).is_file()


def test_persona_prompt_renders_with_new_bible(bible: dict[str, Any]) -> None:
    env = Environment(undefined=StrictUndefined)
    template = env.from_string((PROMPTS_DIR / "system_persona.md").read_text(encoding="utf-8"))
    rendered = template.render(**bible)
    assert "Лёха Снегерьков" in rendered
    assert "Рита" in rendered
    assert "Иваныч" in rendered


async def test_real_pool_contains_pilot_offer() -> None:
    from src.integrations.affiliate.local_yaml_provider import LocalYamlOfferProvider

    provider = LocalYamlOfferProvider()
    offers = await provider.fetch_active_offers()
    food = next(offer for offer in offers if offer.id == "food_delivery_01")
    assert food.promo_code == "СНЕГЕРЬ15"
    assert "household" in food.tags
    link = await provider.generate_deeplink("food_delivery_01", str(food.affiliate_url), "ep001")
    assert link.endswith("sub_id=ep001")


async def test_pilot_build_end_to_end(pilot_artifacts: str) -> None:
    fake = _FakeTTS()
    build = await build_pilot(force=True, tts=fake)

    episode = build.episode
    assert episode.id == PILOT_EPISODE_ID == "ep001"
    assert episode.status is EpisodeStatus.SCRIPTED
    assert episode.offer is not None and episode.offer.id == "food_delivery_01"
    assert episode.deeplink is not None and str(episode.deeplink).endswith("sub_id=ep001")
    assert episode.caption is not None
    assert str(episode.caption.cta_url) == str(episode.deeplink)
    assert [s.scene_type for s in episode.scenes] == list(SceneType)
    assert episode.total_duration_sec is not None
    assert 20.0 <= episode.total_duration_sec <= 30.0
    offer_scene = episode.scenes[3]
    assert offer_scene.scene_type is SceneType.OFFER_2026
    assert offer_scene.offer_id == "food_delivery_01"
    assert "СНЕГЕРЬ15" in offer_scene.voiceover_text
    speech = " ".join(s.voiceover_text for s in episode.scenes)
    assert "http" not in speech and "://" not in speech  # ссылка не в речи героя
    assert fake.calls == 6
    assert all(s.word_timings for s in episode.scenes)

    script = resolve_asset_path(f"{pilot_artifacts}/story_engine/script.json")
    assert script.is_file()

    cached = await build_pilot(force=False, tts=_FakeTTS())  # кэш: сеть не нужна
    assert cached.episode.id == "ep001"
    assert len(cached.scene_audio) == 6


def test_web_app_pages(pilot_artifacts: str) -> None:
    async def loader(force: bool) -> PilotBuild:
        return await build_pilot(force=True, tts=_FakeTTS())

    app = create_app(loader=loader)
    with TestClient(app) as client:
        assert client.get("/api/health").json() == {"status": "ok"}

        page = client.get("/")
        assert page.status_code == 200
        assert "Лёха Снегерьков" in page.text
        assert "/assets/character/avatar_ref.jpg" in page.text

        api = client.get("/api/episode/ep001")
        assert api.status_code == 200
        payload = api.json()
        assert payload["episode"]["offer"]["id"] == "food_delivery_01"
        assert payload["scene_audio"][0]["audio_url"].startswith("/media/")
        assert payload["avatar_url"] == "/assets/character/avatar_ref.jpg"

        audio = client.get(payload["scene_audio"][0]["audio_url"])
        assert audio.status_code == 200

        assert client.get("/api/episode/ep999").status_code == 404
        assert client.get("/assets/character/avatar_ref.jpg").status_code == 200
