"""Фабрика httpx.AsyncClient: единые таймауты и настройки.

Правило: все сетевые вызовы в src/adapters/** идут через клиент из этого
модуля (никаких requests / urllib / самодельных сессий).
"""

from __future__ import annotations

import httpx


def make_http_client(base_url: str = "", timeout_sec: float = 60.0) -> httpx.AsyncClient:
    """Создать сконфигурированный AsyncClient (ретраи — tenacity в адаптерах)."""
    return httpx.AsyncClient(
        base_url=base_url or None,
        timeout=httpx.Timeout(timeout_sec),
        follow_redirects=True,
    )
