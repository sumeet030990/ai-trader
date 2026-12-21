"""Offline tests for picking the Binance key from settings. Key values here are made up."""

import pytest

import app.models  # noqa: F401  (loads every table into Base.metadata)
from app.core.config import Settings
from app.db.base import Base
from app.exchanges.credentials import configured_binance_key
from app.exchanges.types import ExchangeMode

LIVE_KEY = "live-key-not-real"
LIVE_SECRET = "live-secret-not-real"
DEMO_KEY = "demo-key-not-real"
DEMO_SECRET = "demo-secret-not-real"


NO_KEYS = {
    "BINANCE_API_KEY": "",
    "BINANCE_API_SECRET": "",
    "BINANCE_DEMO_API_KEY": "",
    "BINANCE_DEMO_API_SECRET": "",
}


def make_settings(environment: str, **keys: str) -> Settings:
    # Ignore .env, and set every key so a value exported in the shell can't leak in.
    values = {**NO_KEYS, **keys}
    return Settings(_env_file=None, ENVIRONMENT=environment, **values)  # type: ignore[call-arg]


ALL_KEYS = {
    "BINANCE_API_KEY": LIVE_KEY,
    "BINANCE_API_SECRET": LIVE_SECRET,
    "BINANCE_DEMO_API_KEY": DEMO_KEY,
    "BINANCE_DEMO_API_SECRET": DEMO_SECRET,
}


@pytest.mark.parametrize("environment", ["development", "test", "staging", ""])
def test_non_production_uses_demo_key(environment: str) -> None:
    key = configured_binance_key(make_settings(environment, **ALL_KEYS))

    assert key.exchange == "binance"
    assert key.mode is ExchangeMode.DEMO
    assert key.is_connected
    assert key.credentials is not None
    assert key.credentials.api_key.get_secret_value() == DEMO_KEY
    assert key.credentials.api_secret.get_secret_value() == DEMO_SECRET


@pytest.mark.parametrize("environment", ["production", "Production", " PRODUCTION "])
def test_production_uses_live_key(environment: str) -> None:
    key = configured_binance_key(make_settings(environment, **ALL_KEYS))

    assert key.mode is ExchangeMode.LIVE
    assert key.credentials is not None
    assert key.credentials.api_key.get_secret_value() == LIVE_KEY
    assert key.credentials.api_secret.get_secret_value() == LIVE_SECRET


def test_live_key_alone_is_not_used_outside_production() -> None:
    settings = make_settings(
        "development", BINANCE_API_KEY=LIVE_KEY, BINANCE_API_SECRET=LIVE_SECRET
    )

    key = configured_binance_key(settings)

    assert key.mode is ExchangeMode.DEMO
    assert not key.is_connected


def test_demo_key_alone_is_not_used_in_production() -> None:
    settings = make_settings(
        "production", BINANCE_DEMO_API_KEY=DEMO_KEY, BINANCE_DEMO_API_SECRET=DEMO_SECRET
    )

    key = configured_binance_key(settings)

    assert key.mode is ExchangeMode.LIVE
    assert not key.is_connected


@pytest.mark.parametrize(
    "keys",
    [
        {},
        {"BINANCE_DEMO_API_KEY": DEMO_KEY},
        {"BINANCE_DEMO_API_SECRET": DEMO_SECRET},
        {"BINANCE_DEMO_API_KEY": "   ", "BINANCE_DEMO_API_SECRET": "   "},
    ],
    ids=["none", "key-only", "secret-only", "blank"],
)
def test_missing_or_partial_key_means_not_connected(keys: dict[str, str]) -> None:
    key = configured_binance_key(make_settings("development", **keys))

    assert key.mode is ExchangeMode.DEMO
    assert key.credentials is None
    assert not key.is_connected


def test_key_values_are_hidden_when_printed() -> None:
    key = configured_binance_key(make_settings("development", **ALL_KEYS))

    for text in (str(key), repr(key), key.model_dump_json()):
        assert DEMO_KEY not in text
        assert DEMO_SECRET not in text


def test_no_database_column_holds_key_values() -> None:
    words = ("api_key", "apikey", "secret", "credential")
    columns = [
        f"{table.name}.{column.name}"
        for table in Base.metadata.tables.values()
        for column in table.columns
        if any(word in column.name.lower() for word in words)
    ]
    tables = [
        name for name in Base.metadata.tables if "credential" in name or "exchange_account" in name
    ]

    assert columns == []
    assert tables == []
