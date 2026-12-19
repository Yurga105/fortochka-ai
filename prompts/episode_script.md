{#- User prompt генерации сценария серии. Рендерится этапом story_engine.
    Переменные: episode_number, episode_id, world.*, offer.*,
    deeplink — трекинг-ссылка с sub_id=episode_id (генерирует код этапа). -#}
СЕРИЯ №{{ episode_number }} (id: {{ episode_id }}).

ПАМЯТЬ СЕРИАЛА (учти всё перечисленное — сериал с непрерывным сюжетом):
- Копилка героя: {{ world.piggy_bank.amount }} ₽ из {{ world.piggy_bank.goal_amount }} ₽
  ({{ world.piggy_bank.goal_label }}).
- Фаза сюжетной арки: {{ world.arc.phase }} — {{ world.arc.description }}
- Краткое содержание предыдущих серий:
{% for s in world.recent_summaries %}  - Серия {{ s.number }}: {{ s.summary }}{% if s.cliffhanger %} (клиффхэнгер: {{ s.cliffhanger }}){% endif %}

{% endfor %}
{% if not world.recent_summaries %}  (это первая серия — задай завязку)
{% endif %}
ПАРТНЁРСКИЙ ОФФЕР ДЛЯ НАТИВНОЙ ИНТЕГРАЦИИ:
- Продукт: {{ offer.name }} ({{ offer.category }})
- УТП: {{ offer.utp }}
- Целевое действие: {{ offer.target_action }}
{% if offer.promo_code %}- Промокод (обязательно проговорить в сцене offer_2026): {{ offer.promo_code }}
{% endif %}
ВАЖНО: партнёрскую ссылку НЕ озвучивать и не упоминать в речи героя —
она публикуется только в caption и Telegram-посте (правило проекта).

ЗАДАЧА: сгенерируй сценарий серии из 6 сцен строго по порядку:
hook -> life_90s -> window_travel -> offer_2026 -> return_90s -> cliffhanger.

Верни ТОЛЬКО валидный JSON по схеме Episode:
{
  "id": "{{ episode_id }}",
  "number": {{ episode_number }},
  "title": "...",
  "offer_id": "{{ offer.id }}",
  "scenes": [
    {
      "id": "s01_hook",
      "scene_type": "hook",
      "title": "...",
      "location": "kitchen_90s",
      "visual_prompt": "... (промпт кадра, 9:16, с внешностью героя из библии)",
      "visual_negative_prompt": "...",
      "voiceover_text": "... (речь героя)",
      "duration_sec": 4.0,
      "offer_id": null
    }
  ],
  "caption": {
    "instagram_caption": "...",
    "hashtags": ["..."],
    "telegram_post": "...",
    "cta_url": "{{ deeplink }}"
  }
}

Требования: суммарная длительность сцен — 20-30 сек; JSON без markdown-обёртки.
