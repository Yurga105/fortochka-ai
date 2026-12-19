"""Тесты слоя партнёрских офферов: local_yaml/mock-провайдеры, подбор, registry."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from src.adapters.registry import AdapterRegistry
from src.domain.models import AffiliateOffer, EpisodeSummary, PiggyBank, StoryArc, WorldState
from src.infra.settings import AppSettings
from src.integrations.affiliate.admitad_provider import AdmitadProvider
from src.integrations.affiliate.local_yaml_provider import LocalYamlOfferProvider
from src.integrations.affiliate.mock_affiliate import MockAffiliateProvider
from src.pipeline.stages.story_engine import select_relevant_offer

OFFERS_YAML = """
offers:
  - id: tools-set
    name: Набор инструментов
    category: tools
    tags: [tools, diy]
    utp: Доставка за день
    target_action: Заказать по ссылке
    affiliate_url: https://partner.example.com/tools?id=1
    promo_code: OKNO1
    deeplink_template: "https://partner.example.com/tools?id=1&sub_id={sub_id}"
  - id: gadget-x
    name: Гаджет X
    category: gadget
    tags: [gadget, tech]
    utp: Решает за вечер
    target_action: Заказать по ссылке
    affiliate_url: https://partner.example.com/gadget?id=2
  - id: paused-offer
    name: Паузный оффер
    category: tools
    tags: [tools]
    utp: Не должен попасть в выборку
    target_action: Заказать
    affiliate_url: https://partner.example.com/paused?id=3
    status: paused
  - id: bad-template
    name: Кривой шаблон
    category: tools
    tags: [tools]
    utp: Шаблон без плейсхолдера
    target_action: Заказать
    affiliate_url: https://partner.example.com/bad?id=4
    deeplink_template: "https://partner.example.com/bad?id=4"
"""


@pytest.fixture
def offers_file(tmp_path: Path) -> str:
    """Временный ручной пул офферов (абсолютный путь проходит в провайдер)."""
    path = tmp_path / "offers.yaml"
    path.write_text(OFFERS_YAML, encoding="utf-8")
    return str(path)


def make_pool_offer(**overrides: Any) -> AffiliateOffer:
    """Валидный оффер пула для тестов подбора."""
    base: dict[str, Any] = {
        "id": "offer-a",
        "name": "Оффер A",
        "category": "tools",
        "tags": ["tools"],
        "utp": "УТП оффера A",
        "target_action": "Заказать по ссылке",
        "affiliate_url": "https://partner.example.com/a",
    }
    return AffiliateOffer(**{**base, **overrides})


def make_world(**overrides: Any) -> WorldState:
    """Валидное состояние мира для тестов подбора."""
    base: dict[str, Any] = {
        "piggy_bank": PiggyBank(goal_amount=250000, amount=1500),
        "arc": StoryArc(phase="rising"),
        "recent_summaries": [],
    }
    return WorldState(**{**base, **overrides})


# --- LocalYamlOfferProvider -----------------------------------------------------


class TestLocalYamlOfferProvider:
    async def test_fetch_filters_active_and_sets_source(self, offers_file: str) -> None:
        provider = LocalYamlOfferProvider(offers_file)
        offers = await provider.fetch_active_offers()
        assert [offer.id for offer in offers] == ["tools-set", "gadget-x", "bad-template"]
        assert all(offer.source == "local" for offer in offers)

    async def test_fetch_by_category(self, offers_file: str) -> None:
        provider = LocalYamlOfferProvider(offers_file)
        offers = await provider.fetch_active_offers(category="gadget")
        assert [offer.id for offer in offers] == ["gadget-x"]

    async def test_deeplink_from_template(self, offers_file: str) -> None:
        provider = LocalYamlOfferProvider(offers_file)
        deeplink = await provider.generate_deeplink(
            "tools-set", "https://partner.example.com/tools?id=1", "ep001"
        )
        assert deeplink == "https://partner.example.com/tools?id=1&sub_id=ep001"

    async def test_deeplink_appends_sub_id_without_template(self, offers_file: str) -> None:
        provider = LocalYamlOfferProvider(offers_file)
        deeplink = await provider.generate_deeplink(
            "gadget-x", "https://partner.example.com/gadget?id=2", "ep001"
        )
        assert deeplink == "https://partner.example.com/gadget?id=2&sub_id=ep001"

    async def test_deeplink_template_without_placeholder_rejected(
        self, offers_file: str
    ) -> None:
        provider = LocalYamlOfferProvider(offers_file)
        with pytest.raises(ValueError, match="sub_id"):
            await provider.generate_deeplink(
                "bad-template", "https://partner.example.com/bad?id=4", "ep001"
            )

    async def test_deeplink_requires_sub_id(self, offers_file: str) -> None:
        provider = LocalYamlOfferProvider(offers_file)
        with pytest.raises(ValueError, match="sub_id"):
            await provider.generate_deeplink("gadget-x", "https://x.example.com", "")


# --- MockAffiliateProvider ------------------------------------------------------


class TestMockAffiliateProvider:
    async def test_fetch_single_offer(self) -> None:
        provider = MockAffiliateProvider()
        offers = await provider.fetch_active_offers()
        assert len(offers) == 1
        assert offers[0].id == "mock-marketplace"

    async def test_fetch_category_filter(self) -> None:
        provider = MockAffiliateProvider()
        assert await provider.fetch_active_offers(category="gadget") == []

    async def test_deeplink_appends_sub_id_to_query(self) -> None:
        provider = MockAffiliateProvider()
        deeplink = await provider.generate_deeplink(
            "mock-marketplace", "https://partner.example.com/offer?id=42", "ep007"
        )
        assert deeplink == "https://partner.example.com/offer?id=42&sub_id=ep007"


# --- select_relevant_offer ------------------------------------------------------


class TestSelectRelevantOffer:
    def test_prefers_phase_tag_match(self) -> None:
        offers = [
            make_pool_offer(id="offer-a", tags=["tools"]),
            make_pool_offer(id="offer-b", tags=["gadget"]),
        ]
        world = make_world(arc=StoryArc(phase="rising"))
        phase_tags = {"rising": ["tools", "diy"]}
        assert select_relevant_offer(offers, world, phase_tags).id == "offer-a"

    def test_rotation_deprioritizes_recent_offer(self) -> None:
        offers = [
            make_pool_offer(id="offer-a", tags=["tools"]),
            make_pool_offer(id="offer-b", tags=["tools"]),
        ]
        world = make_world(
            recent_summaries=[
                EpisodeSummary(
                    episode_id="ep001", number=1, summary="Серия 1", offer_id="offer-a"
                ),
            ]
        )
        assert select_relevant_offer(offers, world, {}).id == "offer-b"

    def test_recency_prefers_long_unused_offer(self) -> None:
        # оба оффера в окне ротации: побеждает тот, кто не использовался дольше
        # (offer-z «старее», хотя его id лексикографически больше)
        summaries = [
            EpisodeSummary(episode_id="ep003", number=3, summary="S3", offer_id="offer-z"),
            EpisodeSummary(episode_id="ep004", number=4, summary="S4", offer_id="offer-a"),
        ]
        world = make_world(recent_summaries=summaries)
        offers = [make_pool_offer(id="offer-a"), make_pool_offer(id="offer-z")]
        assert select_relevant_offer(offers, world, {}, rotation_window=10).id == "offer-z"

    def test_empty_pool_rejected(self) -> None:
        with pytest.raises(ValueError, match="no active offers"):
            select_relevant_offer([], make_world(), {})

    def test_paused_only_pool_rejected(self) -> None:
        offers = [make_pool_offer(status="paused")]
        with pytest.raises(ValueError, match="no active offers"):
            select_relevant_offer(offers, make_world(), {})

    def test_deterministic_tie_break_by_id(self) -> None:
        offers = [make_pool_offer(id="offer-b"), make_pool_offer(id="offer-a")]
        assert select_relevant_offer(offers, make_world(), {}).id == "offer-a"

    def test_unknown_phase_falls_back_to_neutral_scores(self) -> None:
        world = make_world(arc=StoryArc(phase="unknown-phase"))
        offers = [make_pool_offer(id="offer-a", tags=["tools"])]
        assert select_relevant_offer(offers, world, {"rising": ["tools"]}).id == "offer-a"


# --- AdapterRegistry.affiliate -------------------------------------------------


class TestRegistryAffiliate:
    def test_local_yaml_profile(self) -> None:
        registry = AdapterRegistry(AppSettings(affiliate_provider="local_yaml"))
        assert isinstance(registry.affiliate(), LocalYamlOfferProvider)

    def test_mock_profile(self) -> None:
        registry = AdapterRegistry(AppSettings(affiliate_provider="mock"))
        assert isinstance(registry.affiliate(), MockAffiliateProvider)

    def test_unknown_profile_rejected(self) -> None:
        registry = AdapterRegistry(AppSettings(affiliate_provider="nope"))
        with pytest.raises(ValueError, match="affiliate provider"):
            registry.affiliate()

    async def test_admitad_stub_raises_on_fetch(self) -> None:
        registry = AdapterRegistry(AppSettings(affiliate_provider="admitad"))
        provider = registry.affiliate()
        assert isinstance(provider, AdmitadProvider)
        with pytest.raises(NotImplementedError):
            await provider.fetch_active_offers()

