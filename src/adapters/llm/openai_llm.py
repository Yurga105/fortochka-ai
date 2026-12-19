"""OpenAI-адаптер LLM (также подходит для Groq и прочих OpenAI-совместимых API).

Контракт: implements src.ports.llm.LLMProvider.
Специфика: response_format=json_schema (structured outputs), ретраи через tenacity.
"""

from __future__ import annotations

from typing import ClassVar, TypeVar

from pydantic import BaseModel

from src.ports.llm import LLMProvider

TSchema = TypeVar("TSchema", bound=BaseModel)


class OpenAILLMAdapter(LLMProvider):
    """Async-клиент OpenAI Chat Completions со structured outputs."""

    name: ClassVar[str] = "openai"

    def __init__(self, model: str, api_key: str, base_url: str | None = None) -> None:
        self._model = model
        self._api_key = api_key
        self._base_url = base_url

    async def generate_structured(
        self, system_prompt: str, user_prompt: str, schema_type: type[TSchema]
    ) -> TSchema:
        """Сгенерировать JSON и провалидировать его схемой schema_type."""
        raise NotImplementedError("Milestone: story engine")
