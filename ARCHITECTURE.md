# Архитектура — AI Content Factory «Окно в 2026»

Автономная фабрика коротких вертикальных видео (Instagram Reels, 9:16,
1080x1920, 20-30 сек): сериал с непрерывным сюжетом, нативной интеграцией
партнёрских офферов и гарантией визуально-голосовой консистентности героя.

## 1. Принципы

1. **Hexagonal (Ports & Adapters) + Pipeline.** Домен в центре; каждая внешняя
   система за Protocol-интерфейсом; смена вендора — строкой в `.env`.
2. **Идемпотентные, возобновляемые этапы.** Статус эпизода — конечный автомат;
   артефакты каждого этапа на диске; реран продолжает с места сбоя.
3. **Mock-first.** У каждого порта есть mock-адаптер: пайплайн работает без
   ключей и GPU — с первого дня.
4. **Консистентность героя — инвариант, а не фича.** Лицо, голос и базовая
   локация залочены (config/character_bible.yaml -> consistency_locks).

## 2. Слои и направление зависимостей

```mermaid
flowchart LR
    subgraph delivery["Доставка (entrypoints)"]
        CLI["cli.py / main.py (Typer)"]
        WEB["web/app.py (FastAPI витрина)"]
    end
    subgraph orchestration["Оркестрация"]
        RUN["pipeline/runner.py"]
        ST["pipeline/stages/* (5 этапов)"]
        CTX["pipeline/context.py"]
    end
    subgraph core["Ядро (чистое)"]
        DM["domain/models.py (Pydantic)"]
        PORTS["ports/* (Protocol)"]
    end
    subgraph outside["Внешний мир (изоляция)"]
        ADP["adapters/* (вендоры)"]
        INT["integrations/affiliate/* (CPA-сети)"]
        REG["adapters/registry.py"]
    end
    subgraph infra["Инфраструктура"]
        SET["infra/settings.py"]
        DB["infra/db/* (SQLAlchemy async)"]
        LOG["infra/logging.py (loguru)"]
        HTTP["infra/http.py (httpx)"]
        FFM["infra/ffmpeg.py"]
    end
    CLI --> RUN
    WEB --> INT
    WEB --> ADP
    RUN --> ST
    ST --> CTX
    ST --> PORTS
    ST --> REG
    REG --> ADP
    REG --> INT
    ADP --> PORTS
    INT --> PORTS
    ADP --> HTTP
    INT --> HTTP
    ST --> DM
    RUN --> DB
    DB --> DM
    ST --> SET
    ST --> FFM
```

Правила зависимостей (зафиксированы в `.clinerules`):

- `domain` не импортирует ничего, кроме pydantic.
- `ports` импортирует только `domain`.
- `adapters` и `integrations` реализуют `ports`; вендорские SDK/HTTP —
  только в этих двух зонах изоляции (`integrations` — партнёрские CPA-сети).
- `pipeline` оркестрирует порты и домен; в БД пишет только runner.
- `web` — delivery-слой локальной витрины пилота: как cli/main, вправе
  импортировать adapters/integrations; не пишет в БД и не переводит статусы.
- `infra` — технический фундамент; не знает о пайплайне.

## 3. Пайплайн серии (state machine эпизода)

```mermaid
stateDiagram-v2
    [*] --> PLANNED
    PLANNED --> SCRIPTED: story_engine
    SCRIPTED --> AUDIO_READY: media_audio
    AUDIO_READY --> VIDEO_READY: media_video
    VIDEO_READY --> COMPOSED: composer
    COMPOSED --> PUBLISHED: publisher
    PLANNED --> FAILED: error
    SCRIPTED --> FAILED: error
    AUDIO_READY --> FAILED: error
    VIDEO_READY --> FAILED: error
    COMPOSED --> FAILED: error
    FAILED --> SCRIPTED: retry (resume)
```

| # | Этап (Stage) | requires -> produces | Вход | Выход / артефакты |
|---|--------------|----------------------|------|-------------------|
| 1 | `story_engine` | PLANNED -> SCRIPTED | WorldState, пул офферов | `script.json`: scenes, caption, deeplink |
| 2 | `media_audio` | SCRIPTED -> AUDIO_READY | scenes[].voiceover_text | `voice.wav`, `subtitles.srt`, word_timings |
| 3 | `media_video` | AUDIO_READY -> VIDEO_READY | visual_prompt, face ref | `frame_*.png`, `clip_*.mp4` |
| 4 | `composer` | VIDEO_READY -> COMPOSED | clips + srt + style | `storage/renders/{id}.mp4` (9:16) |
| 5 | `publisher` | COMPOSED -> PUBLISHED | final_render, caption | publish_log, URL Reels + пост TG |

Артефакты этапов: `storage/artifacts/{episode_id}/{stage_name}/` — относительные
пути хранятся в payload эпизода (AssetRef), абсолютные — только в рантайме.

## 4. Ports & Adapters (изоляция внешних систем)

| Порт (src/ports/) | Реализации (src/adapters/ + src/integrations/) | Env-выбор | Назначение |
|-------------------|-----------------------------------------------|-----------|------------|
| `LLMProvider` | openai / ollama / mock | `LLM_PROVIDER` | сценарий, caption (structured outputs) |
| `TTSProvider` | edge (рабочий: mp3 + word boundaries) / elevenlabs / xtts / mock | `TTS_PROVIDER` | озвучка одним голосом |
| `SubtitleTimingsProvider` | whisper_local / mock | `STT_PROVIDER` | пословные тайминги субтитров |
| `ImageGenProvider` | comfyui / cloud / mock | `IMAGEGEN_PROVIDER` | кадры с IPAdapter-референсом лица |
| `LipSyncProvider` | musetalk / mock | `LIPSYNC_PROVIDER` | губы под аудиодорожку |
| `VideoHostProvider` | s3_r2 / mock | `S3_*` | публичный URL mp4 для IG |
| `SocialPublisher` | instagram_graph / telegram_bot / mock | `IG_*`, `TG_*` | публикация Reels и поста |
| `AffiliateProvider` | local_yaml / mock (admitad, epn — заглушки) | `AFFILIATE_PROVIDER` | пул офферов + deeplink (sub_id=episode_id) |

Сборка зависимостей — `src/adapters/registry.py` (фабрика по профилям из
`.env` + `config/providers/*.yaml`). Groq и прочие OpenAI-совместимые API
переиспользуют openai-адаптер через `base_url`. Партнёрские CPA-сети живут
в отдельной зоне изоляции `src/integrations/**` (файлы `<vendor>_provider.py`,
общий ABC `BaseAffiliateProvider`), но подчиняются тем же правилам; MVP-пул —
ручной `config/offers.yaml` (профиль `local_yaml`), синхронизация с сетями —
`OfferSyncService` (заглушка до M1).

## 5. Данные

- **SQLite (async, aiosqlite, SQLAlchemy 2.0)**: `episodes`, `offers`,
  `world_state` (singleton), `publish_log`. Payload-колонки = JSON
  Pydantic-моделей; конвертация — репозитории `src/infra/db/repositories.py`.
- **Файловое хранилище**: `assets/` (референсы героя, оверлеи, шрифты — в git)
  и `storage/` (БД, артефакты, рендеры — runtime, в .gitignore).
- **Медиа в домене**: только относительные пути (`AssetRef.path`).

## 6. Конфигурация

| Источник | Что содержит | Кто читает |
|----------|--------------|------------|
| `.env` (pydantic-settings) | секреты, выбор провайдеров, `DB_URL` | `infra/settings.py` |
| `config/app.yaml` | формат эпизода, лимиты, расписание | runner, publisher |
| `config/offers.yaml` | ручной MVP-пул офферов + deeplink-шаблоны | `integrations/affiliate/local_yaml` |
| `config/character_bible.yaml` | паспорт героя (Лёха Снегерьков), лор, consistency_locks | story_engine, промпты, src/web |
| `config/visual_style.yaml` | VHS-грейдинг, субтитры, оверлеи | composer |
| `config/providers/*.yaml` | параметры профилей вендоров | adapters |
| `prompts/*.md` | Jinja2-шаблоны промптов LLM | story_engine |

## 7. Консистентность героя

- **Лицо**: эталонный кадр `assets/character/avatar_ref.jpg` (reference_image в
  библии, lock `face_reference`) -> прокидывается в ImageGen (IPAdapter /
  character reference). Смена = миграция.
- **Голос**: `character_bible.yaml -> voice` (профиль + voice id); TTS-результат
  содержит `voice_profile` для аудита.
- **Сюжет**: `WorldState` (копилка, фаза арки, sliding-window summary последних
  серий) подмешивается в промпт сценария.
- **Артефакты генерации маскируются** VHS-грейдингом (зерно, скан-линии).

## 8. Публикация

1. `publisher` загружает mp4 в S3/R2 -> публичный URL.
2. Instagram Graph API: контейнер REELS (`is_ai_generated=true`) -> publish.
3. Telegram Bot API: пост-«прокладка» с партнёрской ссылкой.
4. Факты — в `publish_log`; WorldState обновляется (память, копилка).

## 9. Стек

Python 3.11+ · pydantic v2 · pydantic-settings · httpx · SQLAlchemy 2.0
(async) + aiosqlite · loguru · typer · Jinja2 · PyYAML · ffmpeg-python ·
edge-tts · openai · boto3 · tenacity · fastapi · uvicorn (витрина пилота).
Dev: pytest, pytest-asyncio, ruff, mypy.
Локальные модели (optional extra `local`): faster-whisper, imageio-ffmpeg.

## 10. Дорожная карта

- **M0 (готово)**: скелет — домен, порты, адаптеры-заглушки, конфиги, промпты
  (+ слой affiliate: ручной local_yaml-пул, подбор оффера, deeplink; + пилот:
  EdgeTTSAdapter, сборка ep001, веб-витрина `fortochka web`).
- **M1**: persistence + runner (реальные БД-репозитории, resume).
- **M2**: story engine (LLM-генерация сценария по схеме Episode).
- **M3**: media audio (Edge-TTS + Whisper, srt/ass).
- **M4**: media video (ComfyUI + MuseTalk).
- **M5**: composer (ffmpeg: VHS, субтитры, оверлей).
- **M6**: publisher (S3/R2 + Instagram + Telegram, расписание).

## 11. Разработка

```bash
python -m venv .venv && .venv\Scripts\Activate.ps1   # или source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env        # по умолчанию все провайдеры = mock
pytest
ruff check src tests scripts
python -m src.cli --help    # CLI фабрики
fortochka web               # витрина пилота: http://127.0.0.1:8000
```

Известное ограничение окружения: ffmpeg и uv могут отсутствовать в PATH —
бинарник ищется через `imageio-ffmpeg` (extra `local`), а установка проекта
поддерживает и pip, и uv.

