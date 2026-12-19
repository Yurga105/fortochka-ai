"""Базовый класс провайдеров партнёрских офферов (ABC поверх Protocol).

Вход: profile-словарь из config/providers/affiliate.yaml + секреты из .env.
Выход: подклассы реализуют fetch_active_offers / generate_deeplink.
Инварианты:
  - implements src.ports.affiliate.AffiliateProvider (явное наследование);
  - сеть — только httpx.AsyncClient из src/infra/http.py;
  - состояния между вызовами, кроме конфигурации, нет;
  - ретраи (tenacity) и rate limit — ответственность конкретного провайдера.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, ClassVar

import httpx
from pydantic import SecretStr

from src.domain.models import AffiliateOffer
from src.infra.http import make_http_client
from src.ports.affiliate import AffiliateProvider


class BaseAffiliateProvider(AffiliateProvider, ABC):
    """Общий фундамент провайдеров CPA-сетей: конфиг + HTTP-клиент."""

    name: ClassVar[str]

    def __init__(
        self,
        *,
        profile: dict[str, Any] | None = None,
        api_key: SecretStr | None = None,
        base_url: str | None = None,
    ) -> None:
        self._profile: dict[str, Any] = profile or {}
        self._api_key = api_key
        self._base_url: str | None = base_url or self._profile.get("base_url")

    @property
    def timeout_sec(self) -> float:
        """Таймаут профиля (сек), дефолт 30."""
        return float(self._profile.get("timeout_sec", 30.0))

    def _http_client(self) -> httpx.AsyncClient:
        """Сконфигурированный клиент (base_url + таймаут из профиля)."""
        return make_http_client(base_url=self._base_url or "", timeout_sec=self.timeout_sec)

    @abstractmethod
    async def fetch_active_offers(self, category: str | None = None) -> list[AffiliateOffer]:
        """Вернуть активные офферы пула (опционально по категории)."""

    @abstractmethod
    async def generate_deeplink(self, offer_id: str, target_url: str, sub_id: str) -> str:
        """Вернуть трекинг-ссылку на целевое действие с sub_id (= episode_id)."""
