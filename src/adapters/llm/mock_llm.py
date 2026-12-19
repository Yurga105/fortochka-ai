"""Mock-адаптер LLM: детерминированные заглушки без сети (dev/tests).

Контракт: implements src.ports.llm.LLMProvider.
TODO: читать canned-payload из tests/fixtures по ключу в user_prompt.
"""

from __future__ import annotations

from typing import ClassVar, TypeVar

from pydantic import BaseModel

from src.ports.llm import LLMProvider

TSchema = TypeVar("TSchema", bound=BaseModel)


class MockLLMAdapter(LLMProvider):
    """Офлайн-заглушка LLM."""

    name: ClassVar[str] = "mock"

    async def generate_structured(
        self, system_prompt: str, user_prompt: str, schema_type: type[TSchema]
    ) -> TSchema:
        """Вернуть заготовленный валидный payload (TODO: фикстуры)."""
        raise NotImplementedError("Milestone: story engine")
