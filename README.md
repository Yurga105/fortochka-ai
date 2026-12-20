<div align="center">

# 🪟 AI Content Factory — «Окно в 2026»

Автономная фабрика коротких вертикальных видео (Instagram Reels · 9:16 · 1080×1920 · 20–30 сек):
сериал с непрерывным сюжетом и нативной интеграцией партнёрских офферов (CPA/CPS).

**Герой:** Лёха Снегерьков — работяга из 1993 года (шахтёр, сварщик, механик-самоучка),
обнаруживший окно в будущее прямо на своей кухне.

</div>

## Как это работает

Каждая серия собирается конвейером из пяти этапов (подробности — в [ARCHITECTURE.md](ARCHITECTURE.md)):

| # | Этап | Модуль | Что делает |
|---|------|--------|------------|
| 1 | Story Engine | `src/pipeline/stages/story_engine.py` | Сюжетная память + оффер → сценарий (Pydantic-схема) |
| 2 | Audio | `src/pipeline/stages/media_audio.py` | Озвучка (TTS, один залоченный голос) + тайминги субтитров |
| 3 | Video | `src/pipeline/stages/media_video.py` | Кадры с залоченным лицом + lip-sync |
| 4 | Composer | `src/pipeline/stages/composer.py` | FFmpeg: 9:16, VHS-грейдинг, субтитры, UI-оверлей |
| 5 | Publisher | `src/pipeline/stages/publisher.py` | Instagram Reels (`is_ai_generated=true`) + Telegram |

Состояние сериала (копилка героя, арка, memory прошлых серий) живёт в SQLite.
Каждый этап идемпотентен и возобновляем: упавший реран продолжает с места сбоя.

## Быстрый старт

```bash
# 1. Окружение (Python 3.11+)
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1   Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"

# 2. Конфигурация
cp .env.example .env          # по умолчанию все провайдеры = mock, ключи не нужны

# 3. Проверка скелета
pytest                        # смоук-тесты доменных моделей
ruff check src tests scripts  # линтер

# 4. Витрина пилотной серии (реальная озвучка edge-tts, нужен интернет)
fortochka web                 # http://127.0.0.1:8000 — Reels-симулятор + пульт
```

> `mock`-провайдеры позволяют гонять пайплайн без ключей и GPU. Подключение реальных
> сервисов — переменными `LLM_PROVIDER`, `TTS_PROVIDER`, … в `.env`
> (см. [docs/provider_contracts.md](docs/provider_contracts.md)).

## Структура репозитория

```
config/          YAML-конфиги: персонаж, стиль, профили провайдеров
prompts/         Jinja2-шаблоны промптов LLM
src/domain/      Чистые Pydantic-модели (Episode, Scene, Offer, WorldState)
src/ports/       Protocol-интерфейсы внешних систем (Ports & Adapters)
src/adapters/    Реализации провайдеров (OpenAI, Edge-TTS, ComfyUI, S3, IG, TG, …)
src/pipeline/    Оркестрация: Runner + 5 этапов (stages/)
src/web/         Витрина пилота: сборка ep001 + FastAPI (Reels-симулятор)
src/infra/       Settings, БД (SQLAlchemy async), логи, httpx, ffmpeg
assets/          Референсы лица/голоса героя, оверлеи, шрифты
storage/         Runtime: SQLite, артефакты этапов, финальные рендеры
tests/           pytest
docs/            Контракты пайплайна и провайдеров
```

## Документация

- [ARCHITECTURE.md](ARCHITECTURE.md) — слои, контракты, диаграммы
- [docs/pipeline.md](docs/pipeline.md) — контракты этапов и статусы эпизода
- [docs/provider_contracts.md](docs/provider_contracts.md) — матрица «порт → адаптеры → env»
- [.clinerules](.clinerules) — правила для AI-агентов (контекст разработки)
- [config/character_bible.yaml](config/character_bible.yaml) — паспорт героя и consistency-локи

## Статус

Milestone 0 — архитектурный скелет: доменные модели и конфигурации реализованы,
остальные модули — типизированные заглушки с контрактами в docstring.
Сверх M0: слой affiliate (пул офферов, подбор, deeplink) и пилотная Серия №1
«Доставка еды из будущего» — реальная озвучка edge-tts + веб-витрина `fortochka web`.
