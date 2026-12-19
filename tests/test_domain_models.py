"""Смоук-тесты доменных схем: валидные фикстуры + инварианты (pydantic v2)."""

from __future__ import annotations

from typing import Any

import pytest
from pydantic import ValidationError

from src.domain.models import (
    REELS_MAX_DURATION_SEC,
    REELS_MIN_DURATION_SEC,
    AffiliateOffer,
    AssetRef,
    Episode,
    EpisodeSummary,
    PiggyBank,
    Scene,
    SceneType,
    StoryArc,
    WordTiming,
    WorldState,
)

OFFER_ID = "ozon-marketplace"
OFFER_URL = "https://partner.example.com/offer?id=42"
CANONICAL_ORDER = (
    SceneType.HOOK,
    SceneType.LIFE_90S,
    SceneType.WINDOW_TRAVEL,
    SceneType.OFFER_2026,
    SceneType.RETURN_90S,
    SceneType.CLIFFHANGER,
)


def make_offer(**overrides: Any) -> AffiliateOffer:
    """Валидный оффер-фикстура."""
    base: dict[str, Any] = {
        "id": OFFER_ID,
        "name": "Маркетплейс «Всё на свете»",
        "category": "marketplace",
        "utp": "Доставка за один день, без очередей и блатов",
        "target_action": "Оформить заказ по ссылке из описания",
        "affiliate_url": OFFER_URL,
    }
    return AffiliateOffer(**{**base, **overrides})


def make_scene(scene_type: SceneType, **overrides: Any) -> Scene:
    """Валидная сцена-фикстура нужного типа."""
    base: dict[str, Any] = {
        "id": f"s01_{scene_type.value}",
        "scene_type": scene_type,
        "title": f"Сцена: {scene_type.value}",
        "location": "kitchen_90s",
        "visual_prompt": "Советская кухня 1993, герой у окна, тёплый свет, вертикальный кадр 9:16",
        "voiceover_text": "Ну, брат, вот это агрегат!",
        "duration_sec": 4.0,
    }
    if scene_type is SceneType.OFFER_2026:
        base["offer_id"] = OFFER_ID
        base["location"] = "mall_2026"
    return Scene(**{**base, **overrides})


def make_episode(**overrides: Any) -> Episode:
    """Валидный эпизод-фикстура: 6 сцен канонического порядка, 24 сек, оффер."""
    base: dict[str, Any] = {
        "id": "ep001",
        "number": 1,
        "title": "Пилот: окно за холодильником",
        "offer_id": OFFER_ID,
        "offer": make_offer(),
        "scenes": [make_scene(t) for t in CANONICAL_ORDER],
        "status": "scripted",
    }
    return Episode(**{**base, **overrides})


def make_world_state(**overrides: Any) -> WorldState:
    """Валидное состояние мира-фикстура."""
    base: dict[str, Any] = {
        "last_episode_number": 1,
        "piggy_bank": PiggyBank(goal_amount=250000, amount=1500),
        "arc": StoryArc(phase="setup"),
        "recent_summaries": [
            EpisodeSummary(
                episode_id="ep001",
                number=1,
                summary="Герой нашёл окно и сходил в маркетплейс",
                cliffhanger="Что за гул из-за окна?",
            )
        ],
        "active_offer_ids": [OFFER_ID],
    }
    return WorldState(**{**base, **overrides})


# --- WordTiming ---------------------------------------------------------------


class TestWordTiming:
    def test_valid(self) -> None:
        timing = WordTiming(word="агрегат", start=0.0, end=0.4)
        assert timing.end >= timing.start

    def test_end_before_start_rejected(self) -> None:
        with pytest.raises(ValidationError):
            WordTiming(word="агрегат", start=0.5, end=0.4)

    def test_negative_start_rejected(self) -> None:
        with pytest.raises(ValidationError):
            WordTiming(word="агрегат", start=-0.1, end=0.4)


# --- Scene --------------------------------------------------------------------


class TestScene:
    def test_offer_scene_requires_offer_id(self) -> None:
        with pytest.raises(ValidationError, match="offer_2026"):
            make_scene(SceneType.OFFER_2026, offer_id=None)

    def test_offer_scene_with_offer_id_ok(self) -> None:
        scene = make_scene(SceneType.OFFER_2026)
        assert scene.offer_id == OFFER_ID

    def test_hook_scene_without_offer_id_ok(self) -> None:
        scene = make_scene(SceneType.HOOK)
        assert scene.offer_id is None


# --- AssetRef -----------------------------------------------------------------


class TestAssetRef:
    def test_relative_path_ok(self) -> None:
        ref = AssetRef(kind="audio", path="storage/artifacts/ep001/audio/voice.wav")
        assert ref.kind.value == "audio"

    def test_absolute_path_rejected(self) -> None:
        with pytest.raises(ValidationError, match="relative"):
            AssetRef(kind="audio", path="/abs/voice.wav")

    def test_traversal_rejected(self) -> None:
        with pytest.raises(ValidationError, match="relative"):
            AssetRef(kind="audio", path="a/../../etc/passwd")


# --- AffiliateOffer -----------------------------------------------------------


class TestAffiliateOffer:
    def test_valid_offer(self) -> None:
        offer = make_offer()
        assert str(offer.affiliate_url).startswith("https://")

    def test_missing_utp_rejected(self) -> None:
        with pytest.raises(ValidationError):
            make_offer(utp="")

    def test_invalid_url_rejected(self) -> None:
        with pytest.raises(ValidationError):
            make_offer(affiliate_url="not-a-url")

    def test_utm_params_ok(self) -> None:
        offer = make_offer(utm_params={"utm_source": "reels"})
        assert offer.utm_params["utm_source"] == "reels"

    def test_tags_normalized_and_deduped(self) -> None:
        offer = make_offer(tags=[" Tools ", "DIY", "tools"])
        assert offer.tags == ["tools", "diy"]

    def test_blank_tag_rejected(self) -> None:
        with pytest.raises(ValidationError, match="non-empty"):
            make_offer(tags=["   "])

    def test_promo_code_optional(self) -> None:
        assert make_offer().promo_code is None

    def test_promo_code_empty_rejected(self) -> None:
        with pytest.raises(ValidationError):
            make_offer(promo_code="")

    def test_source_and_external_id_ok(self) -> None:
        offer = make_offer(source="admitad", external_id="c42")
        assert offer.source == "admitad"
        assert offer.external_id == "c42"


# --- Episode ------------------------------------------------------------------


class TestEpisode:
    def test_valid_full_episode(self) -> None:
        episode = make_episode()
        assert episode.status.value == "scripted"
        assert episode.total_duration_sec == 24.0
        assert episode.scenes[0].scene_type is SceneType.HOOK

    def test_default_status_is_planned(self) -> None:
        episode = Episode(id="ep001", number=1, title="Пилот", scenes=[])
        assert episode.status.value == "planned"

    def test_first_scene_must_be_hook(self) -> None:
        scenes = [make_scene(t) for t in CANONICAL_ORDER]
        scenes[0] = make_scene(SceneType.LIFE_90S, id="s01_bad")
        with pytest.raises(ValidationError, match="hook"):
            Episode(id="ep001", number=1, title="Пилот", offer_id=OFFER_ID, scenes=scenes)

    def test_last_scene_must_be_cliffhanger(self) -> None:
        scenes = [make_scene(t) for t in CANONICAL_ORDER]
        scenes[-1] = make_scene(SceneType.RETURN_90S, id="s01_bad")
        with pytest.raises(ValidationError, match="cliffhanger"):
            Episode(id="ep001", number=1, title="Пилот", offer_id=OFFER_ID, scenes=scenes)

    def test_scene_order_enforced(self) -> None:
        reordered = (
            SceneType.HOOK,
            SceneType.WINDOW_TRAVEL,
            SceneType.LIFE_90S,
            SceneType.OFFER_2026,
            SceneType.RETURN_90S,
            SceneType.CLIFFHANGER,
        )
        scenes = [make_scene(t) for t in reordered]
        with pytest.raises(ValidationError, match="canonical order"):
            Episode(id="ep001", number=1, title="Пилот", offer_id=OFFER_ID, scenes=scenes)

    def test_duration_bounds_enforced(self) -> None:
        scenes = [make_scene(t, duration_sec=7.0) for t in CANONICAL_ORDER]
        with pytest.raises(ValidationError, match="bounds"):
            Episode(id="ep001", number=1, title="Пилот", offer_id=OFFER_ID, scenes=scenes)

    def test_duration_bounds_constant(self) -> None:
        assert (REELS_MIN_DURATION_SEC, REELS_MAX_DURATION_SEC) == (20.0, 30.0)

    def test_offer_id_mismatch_rejected(self) -> None:
        with pytest.raises(ValidationError, match="offer"):
            make_episode(offer_id="other-offer")

    def test_scene_offer_must_match_episode_offer(self) -> None:
        scenes = [make_scene(t) for t in CANONICAL_ORDER]
        scenes[3] = make_scene(SceneType.OFFER_2026, offer_id="other-offer")
        with pytest.raises(ValidationError, match="offer"):
            Episode(id="ep001", number=1, title="Пилот", offer_id=OFFER_ID, scenes=scenes)

    def test_invalid_id_pattern_rejected(self) -> None:
        with pytest.raises(ValidationError):
            make_episode(id="episode-1")

    def test_deeplink_default_none(self) -> None:
        assert make_episode().deeplink is None

    def test_deeplink_set_ok(self) -> None:
        episode = make_episode(deeplink="https://partner.example.com/go?sub_id=ep001")
        assert episode.deeplink is not None
        assert str(episode.deeplink).endswith("sub_id=ep001")

    def test_deeplink_invalid_url_rejected(self) -> None:
        with pytest.raises(ValidationError):
            make_episode(deeplink="not-a-url")


# --- WorldState ---------------------------------------------------------------


class TestWorldState:
    def test_valid_state(self) -> None:
        state = make_world_state()
        assert state.last_episode_number == 1

    def test_summary_window_enforced(self) -> None:
        summaries = [
            EpisodeSummary(episode_id=f"ep{n:03d}", number=n, summary=f"Серия {n}")
            for n in range(1, 4)
        ]
        with pytest.raises(ValidationError, match="window"):
            make_world_state(recent_summaries=summaries, summary_window=2)

    def test_piggy_bank_negative_rejected(self) -> None:
        with pytest.raises(ValidationError):
            make_world_state(piggy_bank=PiggyBank(amount=-5, goal_amount=100))


class TestPiggyBank:
    def test_progress_capped_at_one(self) -> None:
        bank = PiggyBank(amount=500000, goal_amount=250000)
        assert bank.progress == 1.0

    def test_progress_zero(self) -> None:
        bank = PiggyBank(goal_amount=250000)
        assert bank.progress == 0.0


