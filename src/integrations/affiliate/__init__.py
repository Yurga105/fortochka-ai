"""Провайдеры пула партнёрских офферов (implements src.ports.affiliate).

- local_yaml — ручной пул из config/offers.yaml (MVP-путь, без ключей);
- mock — детерминированная заглушка для dev/tests;
- admitad / epn — CPA-сети (заглушки с контрактом в docstring).
"""

from src.integrations.affiliate.admitad_provider import AdmitadProvider
from src.integrations.affiliate.base import BaseAffiliateProvider
from src.integrations.affiliate.epn_provider import EpnProvider
from src.integrations.affiliate.local_yaml_provider import LocalYamlOfferProvider
from src.integrations.affiliate.mock_affiliate import MockAffiliateProvider

__all__ = [
    "AdmitadProvider",
    "BaseAffiliateProvider",
    "EpnProvider",
    "LocalYamlOfferProvider",
    "MockAffiliateProvider",
]
