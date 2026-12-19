"""Порт: LLM-провайдер структурной генерации текста (сценарии, caption).

Реализации: src/adapters/llm/* (openai / groq / ollama / mock).
Единственная дверь, через которую пайплайн вызывает LLM.
"""

from __future__ import annotations

from typing import ClassVar, Protocol, TypeVar

from pydantic import BaseModel

TSchema = TypeVar("TSchema", bound=BaseModel)


class LLMProvider(Protocol):
    """Контракт LLM: сгенерировать объект, валидируемый Pydantic-схемой.

    Инварианты:
      - ответ обязан проходить валидацию schema_type, иначе — исключение;
      - ретраи (tenacity) — на стороне адаптера; промпты — ответственность caller'а;
      - network-доступ — только через httpx.AsyncClient из src/infra/http.py.
    """

    name: ClassVar[str]

    async def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        schema_type: type[TSchema],
    ) -> TSchema:
        """Вернуть распарсенный и провалидированный экземпляр schema_type."""
        ...
