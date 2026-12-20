"""Сборка пилотной Серии №1 «Доставка еды из будущего» (витрина src/web).

Вход: config/character_bible.yaml (голос героя, внешность), config/offers.yaml
(ручной пул), config/providers/affiliate.yaml (правила подбора оффера).
Выход: PilotBuild — Episode(id=ep001, status=SCRIPTED) с реальной озвучкой
edge-tts (storage/artifacts/ep001/audio/scene_XX.mp3) и артефактом
storage/artifacts/ep001/story_engine/script.json.
Инварианты:
  - оффер и deeplink — через РЕАЛЬНЫЙ affiliate-слой (select_relevant_offer +
    LocalYamlOfferProvider.generate_deeplink, sub_id = episode_id);
  - идемпотентность: пересборка перезаписывает артефакты; при наличии валидного
    script.json TTS не вызывается (сетевая операция);
  - caption.cta_url = episode.deeplink — перезапись кодом, не руками;
  - партнёрская ссылка не звучит в речи героя (только промокод);
  - статус SCRIPTED — пилотный артефакт, а не результат PipelineRunner.
"""

from __future__ import annotations

import asyncio
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Protocol

from loguru import logger
from pydantic import BaseModel, Field, ValidationError

from src.adapters.tts.edge_tts_adapter import EdgeTTSAdapter
from src.domain.models import (
    Episode,
    EpisodeStatus,
    PiggyBank,
    PostCaption,
    Scene,
    SceneType,
    WorldState,
)
from src.infra.paths import resolve_asset_path
from src.infra.settings import load_yaml_config
from src.integrations.affiliate.local_yaml_provider import LocalYamlOfferProvider
from src.pipeline.stages.story_engine import select_relevant_offer
from src.ports.tts import TimedTTSResult

PILOT_EPISODE_ID = "ep001"
PILOT_TITLE = "Серия №1 — Доставка еды из будущего"

_BIBLE_FILE = "config/character_bible.yaml"
_SELECTION_FILE = "config/providers/affiliate.yaml"
_ARTIFACTS_REL = f"storage/artifacts/{PILOT_EPISODE_ID}"  # подменяется в тестах
_PIGGY_GOAL_RUB = 250_000.0  # мечта: гараж с подъёмником и лабораторией
_SCENE_PACE_SEC = 1.0  # пауза между сценами: edge-tts рейтлимитит подряд идущие запросы


class DetailedTTS(Protocol):
    """Минимальный контракт TTS пилота: mp3 + пословные тайминги."""

    async def synthesize_detailed(
        self, text: str, out_path: Path, voice_profile: str
    ) -> TimedTTSResult: ...


class PilotSceneAudio(BaseModel):
    """Аудиодорожка сцены (относительный путь; URL строит web-слой)."""

    scene_id: str
    audio_path: str
    duration_sec: float = Field(ge=0)


class PilotBuild(BaseModel):
    """Результат сборки пилота: эпизод + аудио сцен + метаданные витрины."""

    episode: Episode
    scene_audio: list[PilotSceneAudio] = Field(default_factory=list)
    reference_image: str
    built_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class _SceneSpec(BaseModel):
    """Статичная режиссура пилотной серии (речь — стиль Лёхи из библии)."""

    scene_type: SceneType
    title: str
    location: str
    visual: str
    voiceover_text: str


_NEGATIVE = "text, logos, watermark"

# Речь героя: короткие фразы (~25 с суммарно), без URL — только промокод.
PILOT_SCENES: list[_SceneSpec] = [
    _SceneSpec(
        scene_type=SceneType.HOOK,
        title="Здорово, мужики!",
        location="kitchen_90s",
        visual=(
            "Vertical selfie shot on the 1993 kitchen: the hero leans into an old "
            "camcorder lens with a cheeky grin, pointing thumb at a closed grocery "
            "store through the window."
        ),
        voiceover_text="Здорово, мужики! Ужин нужен, а гастром закрыт.",
    ),
    _SceneSpec(
        scene_type=SceneType.LIFE_90S,
        title="Очередь против смекалки",
        location="kitchen_90s",
        visual=(
            "Vertical shot: the hero by an empty fridge in the 1993 kitchen throws "
            "hands up in comic frustration, a long grocery queue visible through "
            "the window."
        ),
        voiceover_text="Я в шахте пахал, трубы варил — но в очереди стоять увольте!",
    ),
    _SceneSpec(
        scene_type=SceneType.WINDOW_TRAVEL,
        title="Окно гудит",
        location="window_portal_1993",
        visual=(
            "Vertical shot: the hero pushes open an old boarded wooden window "
            "glowing with soft blue light, curtains fluttering toward the glow, "
            "dust in the air."
        ),
        voiceover_text="Полез я, короче, в ваше время на разведку.",
    ),
    _SceneSpec(
        scene_type=SceneType.OFFER_2026,
        title="Еда из телефона",
        location="delivery_2026",
        visual=(
            "Vertical shot: the hero in a bright modern apartment holds a "
            "smartphone with a glowing food-delivery map, a steaming food bag "
            "on the table, amazed but practical expression."
        ),
        voiceover_text=(
            "Потыкал в телефон — за пятнадцать минут еда тут! Промокод СНЕГЕРЬ15."
        ),
    ),
    _SceneSpec(
        scene_type=SceneType.RETURN_90S,
        title="Рита ахнула",
        location="kitchen_90s",
        visual=(
            "Vertical shot: back in the 1993 kitchen, the hero sets steaming food "
            "boxes and grocery bags on the oilcloth table, proud smile."
        ),
        voiceover_text="Рита ахнула! Проверил лично — подвоха нет.",
    ),
    _SceneSpec(
        scene_type=SceneType.CLIFFHANGER,
        title="Окно снова гудит...",
        location="kitchen_90s",
        visual=(
            "Vertical shot: close-up, the hero glances back at the intensifying "
            "glow behind the fridge, raised eyebrow and half-smile, freeze-frame mood."
        ),
        voiceover_text="Промокод и ссылку закинул в Телегу. Окно снова гудит...",
    ),
]


async def build_pilot(*, force: bool = False, tts: DetailedTTS | None = None) -> PilotBuild:
    """Собрать пилот ep001 (или вернуть кэш из script.json, если артефакты целы)."""
    script_path = _script_json_path()
    if not force and script_path.is_file():
        try:
            cached = PilotBuild.model_validate_json(script_path.read_text(encoding="utf-8"))
        except ValidationError:
            logger.warning("Pilot: script.json повреждён — пересборка")
        else:
            if cached.scene_audio and all(
                resolve_asset_path(item.audio_path).is_file() for item in cached.scene_audio
            ):
                return cached
            logger.warning("Pilot: аудио артефакты отсутствуют — пересборка")
    return await _build(tts, force=force)


async def _build(tts: DetailedTTS | None, *, force: bool) -> PilotBuild:
    bible = load_yaml_config(_BIBLE_FILE)
    voice = str(bible["voice"]["edge_tts_voice"])
    rate = str(bible["voice"].get("rate", "+0%"))
    appearance = str(bible["visual_identity"]["appearance_prompt"])
    reference_image = str(bible["visual_identity"]["reference_image"])

    provider = LocalYamlOfferProvider()
    offers = await provider.fetch_active_offers()
    selection = load_yaml_config(_SELECTION_FILE).get("selection", {})
    world = WorldState(piggy_bank=PiggyBank(goal_amount=_PIGGY_GOAL_RUB))
    offer = select_relevant_offer(
        offers,
        world,
        phase_tags=selection.get("phase_tags", {}),
        rotation_window=int(selection.get("rotation_window", 3)),
    )
    logger.info(
        "Pilot {}: оффер '{}' подобран по фазе '{}'", PILOT_EPISODE_ID, offer.id, world.arc.phase
    )
    deeplink = await provider.generate_deeplink(
        offer.id, str(offer.affiliate_url), sub_id=PILOT_EPISODE_ID
    )

    tts_adapter = tts or EdgeTTSAdapter(voice=voice, rate=rate)
    scenes: list[Scene] = []
    scene_audio: list[PilotSceneAudio] = []
    for index, spec in enumerate(PILOT_SCENES, start=1):
        scene_id = f"scene_{index:02d}"
        rel_audio = f"{_ARTIFACTS_REL}/audio/{scene_id}.mp3"
        result = None if force else _load_scene_cache(scene_id, spec.voiceover_text)
        if result is None:
            result = await tts_adapter.synthesize_detailed(
                spec.voiceover_text, resolve_asset_path(rel_audio), voice
            )
            sidecar = json.dumps(
                {"text": spec.voiceover_text, "result": result.model_dump(mode="json")},
                ensure_ascii=False,
                indent=2,
            )
            await asyncio.to_thread(_write_json, _scene_cache_path(scene_id), sidecar)
            await asyncio.sleep(_SCENE_PACE_SEC)
        scene_audio.append(
            PilotSceneAudio(
                scene_id=scene_id, audio_path=rel_audio, duration_sec=result.duration_sec
            )
        )
        scenes.append(
            Scene(
                id=scene_id,
                scene_type=spec.scene_type,
                title=spec.title,
                location=spec.location,
                visual_prompt=f"{spec.visual} {appearance}",
                visual_negative_prompt=_NEGATIVE,
                voiceover_text=spec.voiceover_text,
                duration_sec=round(result.duration_sec, 3),
                offer_id=offer.id if spec.scene_type is SceneType.OFFER_2026 else None,
                word_timings=result.word_timings,
            )
        )
        logger.info(
            "Pilot {}: {} озвучена ({:.1f} с)", PILOT_EPISODE_ID, scene_id, result.duration_sec
        )

    episode = Episode(
        id=PILOT_EPISODE_ID,
        number=1,
        title=PILOT_TITLE,
        status=EpisodeStatus.SCRIPTED,
        offer_id=offer.id,
        offer=offer,
        deeplink=deeplink,
        scenes=scenes,
        caption=PostCaption(
            instagram_caption=(
                "Лёха из 1993 года просто хотел ужин — а нашёл окно в будущее! 🪟 "
                "Доставка еды за 15 минут: без очередей, без «гастром закрыт». "
                f"Промокод {offer.promo_code} на первый заказ — ссылка в телеграме. "
                "Проверено лично: подвоха нет 😉"
            ),
            hashtags=["окно2026", "доставкаеды", "сериалы", "реклама", "интеграция"],
            telegram_post=(
                "Пилотная серия: Лёха Снегерьков заказывает ужин из будущего 🍕\n\n"
                f"Промокод {offer.promo_code} на первый заказ.\n"
                f"Забрать как герой: {deeplink}\n\nРеклама. Интеграция."
            ),
            cta_url=deeplink,
        ),
    )
    build = PilotBuild(episode=episode, scene_audio=scene_audio, reference_image=reference_image)
    await asyncio.to_thread(_write_json, _script_json_path(), build.model_dump_json(indent=2))
    logger.info(
        "Pilot {}: собрана, итого {:.1f} с, артефакт {}",
        PILOT_EPISODE_ID,
        episode.total_duration_sec or 0.0,
        _script_json_path(),
    )
    return build


def _script_json_path() -> Path:
    return resolve_asset_path(f"{_ARTIFACTS_REL}/story_engine/script.json")


def _scene_cache_path(scene_id: str) -> Path:
    return resolve_asset_path(f"{_ARTIFACTS_REL}/audio/{scene_id}.json")


def _load_scene_cache(scene_id: str, text: str) -> TimedTTSResult | None:
    """Кэш озвучки сцены (mp3 + тайминги): докатить недособранную серию без сети.

    Сверяет текст сцены: если реплика изменилась — кэш устарел, озвучка заново.
    """
    cache_path = _scene_cache_path(scene_id)
    mp3_path = resolve_asset_path(f"{_ARTIFACTS_REL}/audio/{scene_id}.mp3")
    if not (cache_path.is_file() and mp3_path.is_file()):
        return None
    try:
        data = json.loads(cache_path.read_text(encoding="utf-8"))
        if data.get("text") != text:
            return None
        return TimedTTSResult.model_validate(data["result"])
    except (ValidationError, KeyError, TypeError, ValueError):
        return None


def _write_json(path: Path, payload: str) -> None:
    """Синхронная запись артефакта (только через asyncio.to_thread)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(payload, encoding="utf-8")

