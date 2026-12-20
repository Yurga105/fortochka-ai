"""Контракты EdgeTTSAdapter (без сети) и TimedTTSResult."""

from __future__ import annotations

from pathlib import Path

import pytest

from src.adapters.tts.edge_tts_adapter import EdgeTTSAdapter
from src.domain.models import AssetKind, AssetRef
from src.ports.tts import TimedTTSResult


def test_adapter_name() -> None:
    assert EdgeTTSAdapter().name == "edge"


async def test_empty_text_rejected_before_network(tmp_path: Path) -> None:
    adapter = EdgeTTSAdapter(voice="ru-RU-DmitryNeural")
    with pytest.raises(ValueError, match="non-empty"):
        await adapter.synthesize_detailed("   ", tmp_path / "x.mp3", "ru-RU-DmitryNeural")


def test_timed_tts_result_defaults() -> None:
    audio = AssetRef(kind=AssetKind.AUDIO, path="storage/artifacts/x.mp3")
    result = TimedTTSResult(audio=audio, voice_profile="ru-RU-DmitryNeural", duration_sec=1.5)
    assert result.word_timings == []
    assert result.duration_sec == 1.5
