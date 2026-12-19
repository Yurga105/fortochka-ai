"""Слой портов: Protocol-интерфейсы всех внешних систем (Ports & Adapters).

Правило: pipeline и domain знают об внешних системах ТОЛЬКО через эти протоколы.
Имена вендоров здесь запрещены — их место в src/adapters/**.
"""

from src.ports.affiliate import AffiliateProvider
from src.ports.imagegen import ImageGenProvider, ImageGenRequest
from src.ports.lipsync import LipSyncProvider
from src.ports.llm import LLMProvider
from src.ports.social_publisher import (
    SocialPublisher,
    SocialPublishOutcome,
    SocialPublishRequest,
)
from src.ports.stt import SubtitleTimingsProvider
from src.ports.tts import TTSProvider, TTSResult
from src.ports.video_host import VideoHostProvider

__all__ = [
    "AffiliateProvider",
    "ImageGenProvider",
    "ImageGenRequest",
    "LLMProvider",
    "LipSyncProvider",
    "SocialPublishOutcome",
    "SocialPublishRequest",
    "SocialPublisher",
    "SubtitleTimingsProvider",
    "TTSProvider",
    "TTSResult",
    "VideoHostProvider",
]
