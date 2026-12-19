"""Этап 5 — Publisher: Instagram Reels + Telegram-«прокладка».

Вход: Episode(status=COMPOSED) с final_render и caption.
Выход: Episode(status=PUBLISHED) + записи в publish_log.
Операции: загрузка mp4 в S3/R2 (публичный URL), создание Reels-контейнера
(обязательный is_ai_generated=true), пост в Telegram-канал с оффер-ссылкой.
Провайдеры: VideoHost (s3_r2), Social (instagram_graph / telegram_bot).
"""

from __future__ import annotations

from typing import ClassVar

from src.domain.models import EpisodeStatus
from src.pipeline.context import PipelineContext
from src.pipeline.stages.base import Stage


class PublisherStage(Stage):
    """Публикация серии по расписанию и логирование фактов."""

    name: ClassVar[str] = "publisher"
    requires: ClassVar[EpisodeStatus] = EpisodeStatus.COMPOSED
    produces: ClassVar[EpisodeStatus] = EpisodeStatus.PUBLISHED

    async def run(self, ctx: PipelineContext) -> None:
        """Загрузить видео, опубликовать Reels и пост, обновить WorldState."""
        raise NotImplementedError("Milestone: publisher")
