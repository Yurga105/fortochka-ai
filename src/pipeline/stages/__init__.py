"""Этапы пайплайна (контракты и порядок — в docs/pipeline.md)."""

from src.pipeline.stages.base import Stage
from src.pipeline.stages.composer import ComposerStage
from src.pipeline.stages.media_audio import MediaAudioStage
from src.pipeline.stages.media_video import MediaVideoStage
from src.pipeline.stages.publisher import PublisherStage
from src.pipeline.stages.story_engine import StoryEngineStage

STAGES: tuple[type[Stage], ...] = (
    StoryEngineStage,
    MediaAudioStage,
    MediaVideoStage,
    ComposerStage,
    PublisherStage,
)

__all__ = [
    "STAGES",
    "ComposerStage",
    "MediaAudioStage",
    "MediaVideoStage",
    "PublisherStage",
    "Stage",
    "StoryEngineStage",
]
