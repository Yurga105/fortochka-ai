{#- User prompt генерации текстов публикации (caption + Telegram-«прокладка»). -#}
СЕРИЯ №{{ episode_number }} «{{ episode_title }}».
Краткое содержание серии: {{ episode_summary }}

Партнёрский оффер: {{ offer.name }} — {{ offer.utp }}.
Целевое действие: {{ offer.target_action }}.
Партнёрская ссылка (вставить в конец поста, НЕ в речь): {{ offer.affiliate_url }}

ЗАДАЧА: сгенерируй тексты публикации в JSON:
{
  "instagram_caption": "2-4 строки юмора в духе героя + CTA по офферу",
  "hashtags": ["5-8 релевантных хэштегов"],
  "telegram_post": "пост для канала-«прокладки»: пересказ серии + ссылка",
  "cta_url": "{{ offer.affiliate_url }}"
}

Тон: {{ character.speech_style.manner }}. Без маркетингового спама.
