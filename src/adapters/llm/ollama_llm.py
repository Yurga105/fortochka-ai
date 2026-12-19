"""Ollama-адаптер LLM: локальные open-source модели (qwen, llama, mistral).

Контракт: implements src.ports.llm.LLMProvider.
Специфика: /api/chat + format=json (JSON-схема модели).
"""

from __future__ import annotations

from typing import ClassVar, TypeVar

from pydantic import BaseModel

from src.ports.llm import LLMProvider

TSchema = TypeVar("TSchema", bound=BaseModel)


class OllamaLLMAdapter(LLMProvider):
    """HTTP-клиент локального Ollama-сервера."""

    name: ClassVar[str] = "ollama"

    def __init__(self, base_url: str, model: str) -> None:
        self._base_url = base_url
        self._model = model

    async def generate_structured(
        self, system_prompt: str, user_prompt: str, schema_type: type[TSchema]
    ) -> TSchema:
        """Сгенерировать JSON и провалидировать его схемой schema_type."""
        raise NotImplementedError("Milestone: story engine")
