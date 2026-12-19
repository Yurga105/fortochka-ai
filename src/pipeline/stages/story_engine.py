"""Этап 1 — Story Engine: контекст + оффер -> структурированный сценарий.

Вход: Episode(status=PLANNED) + WorldState + пул офферов (OfferRepository).
Выход: Episode(status=SCRIPTED): scenes + caption + deeplink; артефакт script.json.
Провайдеры: LLM (src.ports.llm), офферы (src.ports.affiliate).

Порядок работы run() (реализация — milestone: story engine):
  1. Пул активных офферов: OfferRepository.get_active() (синхронизация пула —
     OfferSyncService, вход: CLI sync-offers).
  2. Подбор: select_relevant_offer(offers, world, phase_tags, rotation_window);
     параметры — config/providers/affiliate.yaml -> selection.
  3. Промпт: prompts/episode_script.md — offer.name / utp / target_action /
     promo_code (+ контекст мира из библии и памяти).
  4. LLM.generate_structured(..., schema_type=Episode) — JSON по доменной схеме.
  5. Deeplink: registry.affiliate().generate_deeplink(
     offer.id, offer.affiliate_url, sub_id=episode.id) -> episode.deeplink.
  6. caption.cta_url = episode.deeplink — перезапись кодом, не моделью
     (источник истины — сгенерированный sub_id, а не фантазия LLM).
"""

from __future__ import annotations

from typing import ClassVar

from src.domain.models import AffiliateOffer, EpisodeStatus, OfferStatus, WorldState
from src.pipeline.context import PipelineContext
from src.pipeline.stages.base import Stage

DEFAULT_ROTATION_WINDOW = 3


class StoryEngineStage(Stage):
    """Генерация сценария серии с учётом сюжетной памяти и копилки."""

    name: ClassVar[str] = "story_engine"
    requires: ClassVar[EpisodeStatus] = EpisodeStatus.PLANNED
    produces: ClassVar[EpisodeStatus] = EpisodeStatus.SCRIPTED

    async def run(self, ctx: PipelineContext) -> None:
        """Собрать промпты, вызвать LLM, провалидировать Episode-схему."""
        raise NotImplementedError("Milestone: story engine")


def select_relevant_offer(
    offers: list[AffiliateOffer],
    world: WorldState,
    phase_tags: dict[str, list[str]],
    rotation_window: int = DEFAULT_ROTATION_WINDOW,
) -> AffiliateOffer:
    """Подобрать самый релевантный оффер серии из пула.

    Вход: пул офферов, состояние мира, map «фаза арки -> приоритетные теги»
    (config/providers/affiliate.yaml -> selection.phase_tags), окно ротации.
    Выход: один оффер (максимальный скор).
    Инварианты:
      - детерминированность (без рандома) — идемпотентность повторных ранов;
      - пустой пул ACTIVE-офферов -> ValueError;
      - paused/exhausted не выбираются никогда.

    Скоринг (по убыванию приоритета):
      1. score = |offer.tags ∩ phase_tags[world.arc.phase]| — релевантность фазе;
      2. вне ротации: офферы из последних rotation_window серий
         (world.recent_summaries) понижаются, но НЕ исключаются — пул не
         должен пустеть;
      3. давность: реже использовавшийся раньше — приоритетнее
         (least-recently-used, «никогда не использовался» = самая большая
         давность);
      4. tie-break: лексикографически меньший offer.id.
    """
    active = [offer for offer in offers if offer.status is OfferStatus.ACTIVE]
    if not active:
        raise ValueError("no active offers in the pool")

    phase_key = world.arc.phase.strip().lower()
    phase_tag_set = {tag.strip().lower() for tag in phase_tags.get(phase_key, [])}
    recent_ids = {
        summary.offer_id
        for summary in world.recent_summaries[-rotation_window:]
        if summary.offer_id is not None
    }

    def sort_key(offer: AffiliateOffer) -> tuple[int, bool, int, str]:
        score = len({tag.lower() for tag in offer.tags} & phase_tag_set)
        in_rotation = offer.id in recent_ids
        return (-score, in_rotation, -_recency_rank(world, offer.id), offer.id)

    return sorted(active, key=sort_key)[0]


def _recency_rank(world: WorldState, offer_id: str) -> int:
    """Давность последнего использования оффера: больше = дольше не использовался.

    Оффер, никогда не участвовавший в сериях, получает максимальную давность
    (len(recent_summaries)) — самый приоритетный по критерию «свежести».
    """
    rank = len(world.recent_summaries)
    for offset, summary in enumerate(reversed(world.recent_summaries)):
        if summary.offer_id == offer_id:
            return offset
    return rank

