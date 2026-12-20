"""Edge-TTS-адаптер: бесплатный облачный синтез речи (Microsoft Edge).

Контракт: implements src.ports.tts.TTSProvider.
Голос героя: ru-RU-DmitryNeural — залочен в config/character_bible.yaml (voice).

Вход: text (не пустой), out_path (.mp3), voice_profile (voice id edge-tts;
пустая строка -> голос конструктора).
Выход: TTSResult (контракт порта) или TimedTTSResult с пословными таймингами
(synthesize_detailed): AssetRef с относительным путём и оценкой длительности.
Инварианты:
  - полностью async (edge_tts.Communicate.stream); файловый ввод-вывод — только
    через asyncio.to_thread, без блокировок event loop;
  - пустой text -> ValueError; отсутствие word boundaries -> RuntimeError;
  - время в потоке edge-tts — тики по 100 нс -> конвертация в секунды;
  - длительность = конец последнего слова + хвост тишины (оценка; точную
    длительность mp3 знает плеер).
"""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import ClassVar

import edge_tts
from loguru import logger

from src.domain.models import AssetKind, AssetRef, WordTiming
from src.infra.paths import ROOT_DIR, resolve_asset_path
from src.ports.tts import TimedTTSResult, TTSResult

_TICKS_PER_SEC = 10_000_000  # edge-tts отдаёт времена в 100-наносекундных тиках
_TAIL_PAD_SEC = 0.3  # хвост тишины после последнего слова (оценка длительности)
_MAX_ATTEMPTS = 4  # сервис edge-tts периодически рвёт соединение (рейтлимитинг)
_RETRY_DELAY_SEC = 2.5


class EdgeTTSAdapter:
    """Обёртка над пакетом edge-tts (Communicate; word boundaries -> тайминги)."""

    name: ClassVar[str] = "edge"

    def __init__(self, voice: str = "ru-RU-DmitryNeural", rate: str = "+0%") -> None:
        self._voice = voice
        self._rate = rate

    async def synthesize(self, text: str, out_path: Path, voice_profile: str) -> TTSResult:
        """Синтезировать mp3 и вернуть AssetRef + метаданные голоса (контракт порта)."""
        detailed = await self.synthesize_detailed(text, out_path, voice_profile)
        return TTSResult(
            audio=detailed.audio,
            voice_profile=detailed.voice_profile,
            duration_sec=detailed.duration_sec,
        )

    async def synthesize_detailed(
        self, text: str, out_path: Path, voice_profile: str
    ) -> TimedTTSResult:
        """Синтезировать mp3 и вернуть результат с пословными таймингами."""
        if not text.strip():
            raise ValueError("text must be non-empty")
        voice = voice_profile or self._voice
        absolute_path = out_path if out_path.is_absolute() else resolve_asset_path(str(out_path))
        payload, boundaries = await _stream_with_retries(text, voice, self._rate)
        if not boundaries:
            raise RuntimeError(f"edge-tts: no word boundaries returned (voice={voice})")
        await asyncio.to_thread(_write_audio, absolute_path, payload)
        word_timings = [
            WordTiming(
                word=word,
                start=offset / _TICKS_PER_SEC,
                end=(offset + duration) / _TICKS_PER_SEC,
            )
            for word, offset, duration in boundaries
        ]
        duration_sec = round(word_timings[-1].end + _TAIL_PAD_SEC, 3)
        try:
            relative = absolute_path.resolve().relative_to(ROOT_DIR).as_posix()
        except ValueError as error:
            raise ValueError(f"out_path must be inside project root: {absolute_path}") from error
        audio = AssetRef(
            kind=AssetKind.AUDIO,
            path=relative,
            duration_sec=duration_sec,
            meta={"voice": voice, "rate": self._rate, "format": "mp3"},
        )
        return TimedTTSResult(
            audio=audio,
            voice_profile=voice,
            duration_sec=duration_sec,
            word_timings=word_timings,
        )


def _write_audio(path: Path, payload: bytes) -> None:
    """Синхронная запись аудио (вызывать только через asyncio.to_thread)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)


async def _stream_with_retries(
    text: str, voice: str, rate: str
) -> tuple[bytes, list[tuple[str, int, int]]]:
    """Стриминг edge-tts с повторами; возвращает mp3-байты и word boundaries."""
    last_error: Exception | None = None
    for attempt in range(1, _MAX_ATTEMPTS + 1):
        audio_chunks: list[bytes] = []
        boundaries: list[tuple[str, int, int]] = []
        # edge-tts>=7.x отдаёт SentenceBoundary по умолчанию — для субтитров нужны слова
        communicate = edge_tts.Communicate(
            text=text, voice=voice, rate=rate, boundary="WordBoundary"
        )
        try:
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_chunks.append(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    boundaries.append(
                        (str(chunk["text"]), int(chunk["offset"]), int(chunk["duration"]))
                    )
        except Exception as error:  # только сетевые сбои стрима — повторяем
            last_error = error
            logger.warning(
                "edge-tts: попытка {}/{} не удалась ({}), повтор",
                attempt,
                _MAX_ATTEMPTS,
                error,
            )
            await asyncio.sleep(_RETRY_DELAY_SEC * attempt)
            continue
        return b"".join(audio_chunks), boundaries
    raise RuntimeError(f"edge-tts: сервис недоступен после {_MAX_ATTEMPTS} попыток") from last_error
