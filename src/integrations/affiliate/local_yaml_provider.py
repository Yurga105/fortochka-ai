"""Провайдер ручного пула офферов из config/offers.yaml (MVP-путь).

Вход: offers_file — путь к YAML относительно корня проекта (по умолчанию
config/offers.yaml); абсолютный путь проходит насквозь (удобно для тестов).
Выход: AffiliateOffer-ы с source="local"; deeplink — из deeplink_template.
Инварианты:
  - файл читается при каждом вызове (пул редактируется вручную без рестарта);
  - fetch идемпотентен и не пишет никуда, кроме чтения YAML;
  - запись без deeplink_template -> sub_id добавляется к target_url;
  - deeplink_template обязан содержать плейсхолдер {sub_id}.
"""

from __future__ import annotations

from typing import Any, ClassVar
from urllib.parse import quote, urlsplit

from src.domain.models import AffiliateOffer, OfferStatus
from src.infra.settings import load_yaml_config
from src.integrations.affiliate.base import BaseAffiliateProvider

_SUB_ID_KEY = "sub_id"


class LocalYamlOfferProvider(BaseAffiliateProvider):
    """Ручной пул: config/offers.yaml -> list[AffiliateOffer]."""

    name: ClassVar[str] = "local_yaml"

    def __init__(self, offers_file: str = "config/offers.yaml") -> None:
        super().__init__()
        self._offers_file = offers_file

    async def fetch_active_offers(self, category: str | None = None) -> list[AffiliateOffer]:
        """Активные офферы YAML-пула (статус active, опционально по категории)."""
        offers = [self._build_offer(raw) for raw in self._load_raw()]
        active = [offer for offer in offers if offer.status is OfferStatus.ACTIVE]
        if category is None:
            return active
        return [offer for offer in active if offer.category == category]

    async def generate_deeplink(self, offer_id: str, target_url: str, sub_id: str) -> str:
        """Трекинг-ссылка: deeplink_template с {sub_id} либо target_url + sub_id."""
        if not sub_id:
            raise ValueError("sub_id is required (episode_id)")
        raw = self._find_raw(offer_id)
        template = raw.get("deeplink_template") if raw else None
        if template is not None:
            return self._render_template(str(template), offer_id, sub_id)
        return _append_query_param(target_url, _SUB_ID_KEY, sub_id)

    # --- внутренние хелперы -------------------------------------------------------

    def _load_raw(self) -> list[dict[str, Any]]:
        data = load_yaml_config(self._offers_file)
        raw_offers = data.get("offers", [])
        if not isinstance(raw_offers, list):
            raise ValueError(f"{self._offers_file}: 'offers' must be a list")
        return [dict(item) for item in raw_offers if isinstance(item, dict)]

    def _find_raw(self, offer_id: str) -> dict[str, Any] | None:
        for raw in self._load_raw():
            if raw.get("id") == offer_id:
                return raw
        return None

    @staticmethod
    def _build_offer(raw: dict[str, Any]) -> AffiliateOffer:
        # deeplink_template — транспортная деталь провайдера, не доменное поле.
        payload = {key: value for key, value in raw.items() if key != "deeplink_template"}
        payload.setdefault("source", "local")
        return AffiliateOffer(**payload)

    @staticmethod
    def _render_template(template: str, offer_id: str, sub_id: str) -> str:
        if "{sub_id}" not in template:
            raise ValueError(f"offer '{offer_id}': deeplink_template must contain {{sub_id}}")
        try:
            return template.format(sub_id=quote(sub_id, safe=""))
        except KeyError as error:
            raise ValueError(
                f"offer '{offer_id}': deeplink_template allows only the {{sub_id}} placeholder"
            ) from error


def _append_query_param(url: str, key: str, value: str) -> str:
    """Добавить query-параметр к URL (учитывая существующую query-строку)."""
    separator = "&" if urlsplit(url).query else "?"
    return f"{url}{separator}{key}={quote(value, safe='')}"
