# Контракты провайдеров (Ports & Adapters)

Матрица «возможность -> порт -> адаптеры». Выбор адаптера — env-переменной
(значение = имя профиля в `config/providers/<family>.yaml`); секреты — в `.env`.

| Возможность | Порт (`src/ports/`) | Метод | Адаптеры | Env |
|-------------|--------------------|-------|----------|-----|
| Генерация сценария (JSON по схеме) | `llm.LLMProvider` | `generate_structured(system, user, schema)` | `openai_llm` (OpenAI/Groq), `ollama_llm`, `mock_llm` | `LLM_PROVIDER` |
| Озвучка (один голос героя) | `tts.TTSProvider` | `synthesize(text, out_path, voice_profile)` | `edge_tts_adapter`, `elevenlabs_adapter`, `xtts_local_adapter`, `mock_tts` | `TTS_PROVIDER` |
| Тайминги субтитров | `stt.SubtitleTimingsProvider` | `transcribe_timings(audio, expected_text)` | `whisper_local_adapter`, `mock_stt` | `STT_PROVIDER` |
| Кадры сцен (лицо = ref) | `imagegen.ImageGenProvider` | `generate_frame(request, out_path)` | `comfyui_adapter`, `cloud_imagegen_adapter`, `mock_imagegen` | `IMAGEGEN_PROVIDER` |
| Lip-sync | `lipsync.LipSyncProvider` | `lip_sync(frame, audio, out_path)` | `musetalk_adapter`, `mock_lipsync` | `LIPSYNC_PROVIDER` |
| Публичный URL mp4 | `video_host.VideoHostProvider` | `upload_video(local_path, object_key)` | `s3_r2_adapter` | `S3_*` |
| Публикация | `social_publisher.SocialPublisher` | `publish(request)` | `instagram_graph_adapter`, `telegram_bot_adapter` | `IG_*`, `TG_*` |
| Пул офферов + deeplink | `affiliate.AffiliateProvider` | `fetch_active_offers(category)`, `generate_deeplink(offer_id, target_url, sub_id)` | `src/integrations/affiliate`: `local_yaml_provider`, `mock_affiliate` (admitad, epn — заглушки) | `AFFILIATE_PROVIDER` |

## Правила адаптеров

1. Реализуют Protocol из `src/ports/` (структурная типизация) — модуль в
   `src/adapters/<family>/` (медиа-вендоры, файлы `<vendor>_adapter.py`)
   либо в `src/integrations/<family>/` (партнёрские CPA-сети, файлы
   `<vendor>_provider.py`, общий ABC `BaseAffiliateProvider`).
2. Сеть — только через `httpx.AsyncClient` из `src/infra/http.py`.
3. Ретраи — `tenacity` внутри адаптера; таймауты — из профиля YAML.
4. Ошибка вендора конвертируется в исключение с контекстом (что, где, почему).
5. `mock`-адаптер обязателен для каждого порта (dev/tests без ключей).
6. Никакого кэширования/состояния между вызовами, кроме клиента HTTP.
7. Deeplink уникален на серию: `sub_id = episode_id` проставляет вызывающий;
   провайдер не кэширует сгенерированные ссылки.

## Добавление нового вендора (чек-лист)

1. Модуль `src/adapters/<family>/<vendor>_adapter.py` или
   `src/integrations/<family>/<vendor>_provider.py` с docstring-контрактом.
2. Ветка в `src/adapters/registry.py`.
3. Профиль в `config/providers/<family>.yaml`.
4. Env-переменные в `.env.example` + поля в `src/infra/settings.py`.
5. `mock` для тестов + интеграционный smoke (опционально).
