# Контракты пайплайна

## State machine эпизода

Статусы: `PLANNED -> SCRIPTED -> AUDIO_READY -> VIDEO_READY -> COMPOSED ->
PUBLISHED` (+ `FAILED`). Перевод статусов — исключительная зона
`src/pipeline/runner.py`: этап меняет артефакты, runner — БД и статус.

- **run(episode)**: runner находит первый этап с `requires == episode.status`
  и выполняет этапы по порядку. Успех -> `episode.status = stage.produces`.
- **Ошибка этапа** -> `status = FAILED`, текст в `episode.error`.
- **retry(episode)**: сброс `FAILED -> requires` упавшего этапа и повторный
  прогон (resume). Этапы идемпотентны: артефакты перезаписываются.

## Контракт Stage

```
name:     str            — имя этапа (= имя каталога артефактов)
requires: EpisodeStatus  — входной статус
produces: EpisodeStatus  — выходной статус
run(ctx: PipelineContext) -> None
```

`PipelineContext` (`src/pipeline/context.py`): `episode`, `artifacts_dir`,
`registry` (адаптеры), `config`. Этап НЕ открывает БД-сессии и НЕ делает
сетевых вызовов напрямую — только через `ctx.registry`.

## Этапы и артефакты

Артефакты: `storage/artifacts/{episode_id}/{stage_name}/…`

| Этап | Вход -> Выход | Артефакты | Внешние системы |
|------|---------------|-----------|-----------------|
| story_engine | PLANNED -> SCRIPTED | `script.json` (scenes, caption) | LLM |
| media_audio | SCRIPTED -> AUDIO_READY | `voice.wav`, `subtitles.srt` | TTS, STT |
| media_video | AUDIO_READY -> VIDEO_READY | `frame_{n}.png`, `clip_{n}.mp4` | ImageGen, LipSync |
| composer | VIDEO_READY -> COMPOSED | `storage/renders/{id}.mp4` | ffmpeg (локально) |
| publisher | COMPOSED -> PUBLISHED | `publish_log` (БД) | S3/R2, IG, TG |

## Канонический порядок сцен

`hook -> life_90s -> window_travel -> offer_2026 -> return_90s -> cliffhanger`
(валидатор в `src/domain/models.py::Episode`). Сумма `duration_sec` сцен —
20-30 сек. Сцена `offer_2026` обязана ссылаться на `offer_id` эпизода.

## Сюжетная память

`WorldState` (singleton в БД) подмешивается в промпт story_engine:
копилка (`PiggyBank`), фаза арки (`StoryArc`), sliding-window summaries
последних серий (`EpisodeSummary`, лимит `summary_window`). После успешной
публикации publisher обновляет память и копилку.
