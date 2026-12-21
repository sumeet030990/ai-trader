"""Which Binance key the app uses. Keys come only from settings, never from the database."""

from app.core.config import Settings
from app.exchanges.binance import BinanceCredentials
from app.exchanges.types import ExchangeMode, ExchangeModel

# Live keys are used only here. Every other environment uses demo trading (pretend money).
LIVE_ENVIRONMENT = "production"


class ConfiguredKey(ExchangeModel):
    """The key the app should use. No credentials means "not connected"."""

    exchange: str
    mode: ExchangeMode
    credentials: BinanceCredentials | None

    @property
    def is_connected(self) -> bool:
        return self.credentials is not None


def configured_binance_key(settings: Settings) -> ConfiguredKey:
    """Pick the demo or live Binance key by ENVIRONMENT. An empty key or secret means none."""
    if settings.ENVIRONMENT.strip().lower() == LIVE_ENVIRONMENT:
        mode = ExchangeMode.LIVE
        api_key, api_secret = settings.BINANCE_API_KEY, settings.BINANCE_API_SECRET
    else:
        mode = ExchangeMode.DEMO
        api_key, api_secret = settings.BINANCE_DEMO_API_KEY, settings.BINANCE_DEMO_API_SECRET

    credentials = None
    if api_key.get_secret_value().strip() and api_secret.get_secret_value().strip():
        credentials = BinanceCredentials(api_key=api_key, api_secret=api_secret)
    return ConfiguredKey(exchange="binance", mode=mode, credentials=credentials)
