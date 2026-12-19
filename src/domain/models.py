"""Доменные модели «AI Content Factory — Окно в 2026».

Единственный источник правды о структуре данных проекта.
Слой не имеет внешних зависимостей, кроме pydantic.

Потребители:
  - src/infra/db — сериализация в SQLite (payload-колонки);
  - src/adapters/llm — response_format-схемы генерации сценария;
  - src/pipeline/stages — передача данных между этапами.
"""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from pathlib import PurePosixPath
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator, model_validator

# --- Инварианты формата (общие для всего проекта, не конфиг) -------------------

REELS_WIDTH_PX = 1080
REELS_HEIGHT_PX = 1920
REELS_MIN_DURATION_SEC = 20.0
REELS_MAX_DURATION_SEC = 30.0
SUMMARY_WINDOW_DEFAULT = 10


class SceneType(StrEnum):
    """Канонические типы сцен серии (порядок объявления = порядок в эпизоде)."""

    HOOK = "hook"                    # 0-2 сек: завязка, задержка внимания
    LIFE_90S = "life_90s"            # бытовая проблема 90-х
    WINDOW_TRAVEL = "window_travel"  # переход через окно в 2026-й
    OFFER_2026 = "offer_2026"        # вылазка в 2026 + нативная интеграция оффера
    RETURN_90S = "return_90s"        # возвращение на кухню с добычей и выводом
    CLIFFHANGER = "cliffhanger"      # клиффхэнгер на следующую серию


SCENE_ORDER: dict[SceneType, int] = {
    SceneType.HOOK: 0,
    SceneType.LIFE_90S: 1,
    SceneType.WINDOW_TRAVEL: 2,
    SceneType.OFFER_2026: 3,
    SceneType.RETURN_90S: 4,
    SceneType.CLIFFHANGER: 5,
}


class EpisodeStatus(StrEnum):
    """Статус эпизода в конвейере. Переводит только PipelineRunner."""

    PLANNED = "planned"
    SCRIPTED = "scripted"
    AUDIO_READY = "audio_ready"
    VIDEO_READY = "video_ready"
    COMPOSED = "composed"
    PUBLISHED = "published"
    FAILED = "failed"


class OfferStatus(StrEnum):
    ACTIVE = "active"
    PAUSED = "paused"
    EXHAUSTED = "exhausted"


class PublishPlatform(StrEnum):
    INSTAGRAM = "instagram"
    TELEGRAM = "telegram"


class AssetKind(StrEnum):
    AUDIO = "audio"
    IMAGE = "image"
    VIDEO = "video"
    SUBTITLES = "subtitles"
    OVERLAY = "overlay"
    OTHER = "other"


class AssetRef(BaseModel):
    """Ссылка на медиа-артефакт: путь относительно корня проекта.

    В БД и в доменных моделях храним ТОЛЬКО относительные пути;
    конвертацию в абсолютные делает src/infra/paths.py.
    """

    model_config = ConfigDict(frozen=True)

    kind: AssetKind
    path: str = Field(min_length=1, description="напр. storage/artifacts/ep001/audio/voice.wav")
    duration_sec: float | None = Field(default=None, ge=0)
    meta: dict[str, str] = Field(default_factory=dict)

    @field_validator("path")
    @classmethod
    def _path_must_be_relative(cls, value: str) -> str:
        parts = PurePosixPath(value)
        if parts.is_absolute() or ".." in parts.parts:
            raise ValueError("path must be relative and traversal-free")
        return value


class WordTiming(BaseModel):
    """Пословный тайминг субтитров (источник: STT-адаптер)."""

    model_config = ConfigDict(frozen=True)

    word: str = Field(min_length=1)
    start: float = Field(ge=0)
    end: float = Field(ge=0)

    @model_validator(mode="after")
    def _end_after_start(self) -> Self:
        if self.end < self.start:
            raise ValueError(f"end ({self.end}) must be >= start ({self.start})")
        return self


class Scene(BaseModel):
    """Одна сцена серии: визуальный промпт + текст озвучки + артефакты этапов."""

    id: str = Field(min_length=1, pattern=r"^[a-z0-9_]+$")
    scene_type: SceneType
    title: str = Field(min_length=1)
    location: str = Field(description="kitchen_90s | mall_2026 | pz_point_2026 | ...")
    visual_prompt: str = Field(min_length=1, description="промпт кадра для ImageGen")
    visual_negative_prompt: str = ""
    voiceover_text: str = Field(min_length=1, description="речь героя в этой сцене")
    duration_sec: float | None = Field(default=None, ge=0.5)
    offer_id: str | None = Field(default=None, description="обязателен для scene_type=offer_2026")
    word_timings: list[WordTiming] = Field(default_factory=list)
    image_ref: AssetRef | None = Field(default=None, description="кадр от media_video")
    clip_ref: AssetRef | None = Field(default=None, description="клип с lip-sync")

    @model_validator(mode="after")
    def _offer_scene_requires_offer(self) -> Self:
        if self.scene_type is SceneType.OFFER_2026 and self.offer_id is None:
            raise ValueError("Scene with scene_type=offer_2026 must reference an offer_id")
        return self


class AffiliateOffer(BaseModel):
    """Партнёрский оффер (CPA/CPS) для нативной интеграции в серию."""

    id: str = Field(min_length=1, pattern=r"^[a-z0-9_-]+$")
    name: str = Field(min_length=1, description="напр. «Маркетплейс X»")
    category: str = Field(default="other")
    tags: list[str] = Field(default_factory=list, description="для подбора под фазу сюжетной арки")
    utp: str = Field(min_length=1, description="УТП: чем продукт спасает героя")
    target_action: str = Field(min_length=1, description="целевое действие: order/install/signup")
    promo_code: str | None = Field(default=None, min_length=1, description="промокод для озвучки")
    affiliate_url: HttpUrl
    utm_params: dict[str, str] = Field(default_factory=dict)
    status: OfferStatus = OfferStatus.ACTIVE
    source: str = Field(default="manual", description="local | manual | admitad | epn")
    external_id: str | None = Field(default=None, description="id кампании в партнёрской сети")
    notes: str = ""

    @field_validator("tags")
    @classmethod
    def _normalize_tags(cls, value: list[str]) -> list[str]:
        normalized = [tag.strip().lower() for tag in value]
        if any(not tag for tag in normalized):
            raise ValueError("tags must be non-empty after strip")
        return list(dict.fromkeys(normalized))

    def tracked_url(self) -> str:
        """affiliate_url с добавленными utm_params (query-строкой).

        TODO(milestone: story engine) — реализовать urlencode-склейку.
        """
        raise NotImplementedError


class EpisodeSummary(BaseModel):
    """Краткое содержание прошлой серии — элемент сюжетной памяти (memory)."""

    episode_id: str = Field(min_length=1)
    number: int = Field(ge=1)
    summary: str = Field(min_length=1)
    cliffhanger: str = ""
    offer_id: str | None = None
    published_at: datetime | None = None


class PiggyBank(BaseModel):
    """Копилка героя: прогресс-квест, дублируется UI-оверлеем в видео."""

    currency: str = "RUB"
    amount: float = Field(default=0.0, ge=0)
    goal_amount: float = Field(gt=0)
    goal_label: str = Field(min_length=1, default="Мечта: гараж с подъёмником и лабораторией")

    @property
    def progress(self) -> float:
        """Доля достижения цели, 0.0..1.0."""
        return min(self.amount / self.goal_amount, 1.0)


class StoryArc(BaseModel):
    """Статус сюжетной арки сезона (setup -> ... -> resolution)."""

    season: int = Field(default=1, ge=1)
    phase: str = Field(description="setup | rising | midpoint | climax | resolution")
    description: str = ""


class PostCaption(BaseModel):
    """Тексты публикации: caption Instagram + пост Telegram («прокладка»)."""

    instagram_caption: str = Field(min_length=1)
    hashtags: list[str] = Field(default_factory=list)
    telegram_post: str = Field(min_length=1)
    cta_url: HttpUrl | None = Field(default=None, description="партнёрская ссылка")


class PublishRecord(BaseModel):
    """Факт публикации эпизода на платформе (таблица publish_log)."""

    episode_id: str = Field(min_length=1)
    platform: PublishPlatform
    external_id: str | None = None
    public_url: HttpUrl | None = None
    published_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class Episode(BaseModel):
    """Серия сериала. Payload хранится в SQLite (infra.db.orm.episodes)."""

    id: str = Field(pattern=r"^ep\d{3,}$", description="идентификатор, напр. ep001")
    number: int = Field(ge=1)
    title: str = Field(min_length=1)
    status: EpisodeStatus = EpisodeStatus.PLANNED
    offer_id: str | None = None
    offer: AffiliateOffer | None = Field(default=None, description="снапшот оффера серии")
    deeplink: HttpUrl | None = Field(
        default=None,
        description="трекинг-ссылка серии (sub_id = episode.id); источник истины для publisher",
    )
    scenes: list[Scene] = Field(default_factory=list)
    caption: PostCaption | None = None
    audio_track: AssetRef | None = Field(default=None, description="итоговая озвучка")
    subtitles: AssetRef | None = Field(default=None, description="srt/ass с таймингами")
    final_render: AssetRef | None = Field(default=None, description="финальный mp4 9:16")
    error: str | None = Field(default=None, description="причина статуса failed")
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    @property
    def total_duration_sec(self) -> float | None:
        """Суммарная длительность сцен, если все duration_sec заданы."""
        durations = [s.duration_sec for s in self.scenes]
        if self.scenes and all(d is not None for d in durations):
            return float(sum(d for d in durations if d is not None))
        return None

    @model_validator(mode="after")
    def _validate_offer_consistency(self) -> Self:
        if self.offer is not None and self.offer_id != self.offer.id:
            raise ValueError("episode.offer_id must match episode.offer.id")
        offer_scene_ids = {s.offer_id for s in self.scenes if s.scene_type is SceneType.OFFER_2026}
        if offer_scene_ids and self.offer_id is None:
            raise ValueError("episode with offer_2026 scene must set offer_id")
        if offer_scene_ids and not offer_scene_ids <= {self.offer_id}:
            raise ValueError("scene offer_id must match episode offer_id")
        return self

    @model_validator(mode="after")
    def _validate_structure(self) -> Self:
        if not self.scenes:
            return self  # эпизод в статусе planned может быть ещё без сцен
        if self.scenes[0].scene_type is not SceneType.HOOK:
            raise ValueError("first scene must be a hook")
        if self.scenes[-1].scene_type is not SceneType.CLIFFHANGER:
            raise ValueError("last scene must be a cliffhanger")
        ranks = [SCENE_ORDER[s.scene_type] for s in self.scenes]
        if ranks != sorted(ranks):
            raise ValueError(
                "scenes must follow canonical order: "
                "hook -> life_90s -> window_travel -> offer_2026 -> return_90s -> cliffhanger"
            )
        return self

    @model_validator(mode="after")
    def _validate_duration(self) -> Self:
        total = self.total_duration_sec
        if total is not None and not (REELS_MIN_DURATION_SEC <= total <= REELS_MAX_DURATION_SEC):
            raise ValueError(
                f"total duration {total}s violates Reels bounds "
                f"[{REELS_MIN_DURATION_SEC}s..{REELS_MAX_DURATION_SEC}s]"
            )
        return self


class WorldState(BaseModel):
    """Состояние мира (singleton в БД): копилка, арка, память прошлых серий."""

    last_episode_number: int = Field(default=0, ge=0)
    piggy_bank: PiggyBank
    arc: StoryArc = Field(default_factory=lambda: StoryArc(phase="setup"))
    recent_summaries: list[EpisodeSummary] = Field(default_factory=list)
    active_offer_ids: list[str] = Field(default_factory=list)
    summary_window: int = Field(default=SUMMARY_WINDOW_DEFAULT, ge=1)

    @model_validator(mode="after")
    def _summary_window_bounded(self) -> Self:
        if len(self.recent_summaries) > self.summary_window:
            raise ValueError(
                f"recent_summaries ({len(self.recent_summaries)}) exceeds "
                f"summary_window ({self.summary_window})"
            )
        return self

