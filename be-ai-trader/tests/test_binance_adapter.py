"""Offline tests for the Binance adapter. CCXT's network calls are replaced with fakes."""

import logging
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any, cast
from unittest.mock import AsyncMock

import ccxt.async_support as ccxt
import pytest
from pydantic import SecretStr, ValidationError

from app.core.exceptions import (
    AppException,
    ExchangeAuthException,
    ExchangeException,
    ExchangeNotSupportedException,
    ExchangeRateLimitException,
    ExchangeUnavailableException,
    NotFoundException,
    OrderOutcomeUnknownException,
    OrderRejectedException,
)
from app.exchanges.binance import BINANCE_CAPABILITIES, BinanceAdapter, BinanceCredentials
from app.exchanges.types import (
    ExchangeMode,
    MarketStatus,
    MarketType,
    OrderRequest,
    OrderSide,
    OrderStatus,
    OrderType,
)

SPOT = "BTC/USDT"
PERP = "BTC/USDT:USDT"
FAKE_CREDENTIALS = BinanceCredentials(
    api_key=SecretStr("test-key-not-real"), api_secret=SecretStr("test-secret-not-real")
)
# Error text in the shape Binance sends, including a URL that must never reach users.
SIGNED_URL = "https://demo-api.binance.com/api/v3/order?signature=abc123"


def market(symbol: str, status: str | None = "TRADING", **info: Any) -> dict[str, Any]:
    base, quote = symbol.split(":")[0].split("/")
    return {
        "symbol": symbol,
        "base": base,
        "quote": quote,
        "info": {"status": status, **info},
        "precision": {"amount": 1e-05, "price": 0.01},
        "limits": {"amount": {"min": 1e-05}, "cost": {"min": 5.0}},
    }


def ccxt_order(**changes: Any) -> dict[str, Any]:
    order = {
        "id": "123",
        "clientOrderId": "cid-1",
        "symbol": SPOT,
        "side": "buy",
        "type": "limit",
        "amount": 0.001,
        "filled": 0.0,
        "average": None,
        "status": "open",
        "timestamp": 1_797_000_000_000,
    }
    return order | changes


def limit_order(**changes: Any) -> OrderRequest:
    fields = {
        "symbol": SPOT,
        "side": OrderSide.BUY,
        "type": OrderType.LIMIT,
        "quantity": Decimal("0.001"),
        "price": Decimal("40000.01"),
        "client_order_id": "cid-1",
    }
    return OrderRequest(**(fields | changes))


def mocked(method: object) -> AsyncMock:
    """A client method that a test replaced with a fake, typed as the fake."""
    assert isinstance(method, AsyncMock)
    return method


def client_options(adapter: BinanceAdapter) -> dict[str, Any]:
    return cast(dict[str, Any], adapter._client.options)


def make_adapter(
    market_type: MarketType = MarketType.SPOT, mode: ExchangeMode = ExchangeMode.DEMO
) -> BinanceAdapter:
    adapter = BinanceAdapter(market_type, mode=mode, credentials=FAKE_CREDENTIALS)
    markets = {SPOT: market(SPOT), PERP: market(PERP)}
    adapter._client.load_markets = AsyncMock(return_value=markets)
    return adapter


async def test_capability_map_covers_spot_and_futures() -> None:
    assert BINANCE_CAPABILITIES.exchange == "binance"
    for market_type in MarketType:
        caps = BINANCE_CAPABILITIES.markets[market_type]
        assert caps.order_types == {OrderType.MARKET, OrderType.LIMIT}
        assert caps.exchange_supports_stop_loss
        assert caps.exchange_supports_take_profit
        assert not caps.reports_reduce_only_status
        assert caps.data_limitations  # ticket item 7: limitations are recorded
    futures_notes = " ".join(BINANCE_CAPABILITIES.markets[MarketType.FUTURES].data_limitations)
    assert "no bid or ask" in futures_notes


async def test_client_settings_respect_rate_limits_and_never_retry() -> None:
    spot = BinanceAdapter(MarketType.SPOT, mode=ExchangeMode.DEMO)
    futures = BinanceAdapter(MarketType.FUTURES, mode=ExchangeMode.LIVE)
    assert spot._client.enableRateLimit and futures._client.enableRateLimit
    assert spot._client.rateLimit == 100
    assert client_options(spot)["maxRetriesOnFailure"] == 0
    assert client_options(spot)["fetchMarkets"]["types"] == ["spot"]
    assert client_options(futures)["fetchMarkets"]["types"] == ["linear"]
    assert "demo-api.binance.com" in spot._client.urls["api"]["private"]
    assert "fapi.binance.com" in futures._client.urls["api"]["fapiPublic"]
    assert "demo" not in futures._client.urls["api"]["fapiPublic"]
    await spot.close()
    await futures.close()


async def test_ccxt_debug_logs_with_api_keys_are_switched_off() -> None:
    assert not logging.getLogger("ccxt.async_support.base.exchange").isEnabledFor(logging.DEBUG)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("TRADING", MarketStatus.TRADING),
        ("BREAK", MarketStatus.HALTED),
        ("HALT", MarketStatus.HALTED),
        ("SETTLING", MarketStatus.HALTED),
        ("SOMETHING_NEW", MarketStatus.HALTED),
        (None, MarketStatus.HALTED),
    ],
)
async def test_market_status_is_trading_only_when_binance_says_so(
    raw: str | None, expected: MarketStatus
) -> None:
    adapter = make_adapter()
    mocked(adapter._client.load_markets).return_value = {SPOT: market(SPOT, status=raw)}
    [info] = await adapter.get_markets()
    assert info.status is expected
    assert info.exchange_status == raw
    assert info.quantity_step == Decimal("0.00001")
    assert info.min_order_value == Decimal("5.0")


async def test_futures_contract_status_is_read_too() -> None:
    adapter = make_adapter(MarketType.FUTURES)
    mocked(adapter._client.load_markets).return_value = {
        PERP: market(PERP, status=None, contractStatus="TRADING")
    }
    [info] = await adapter.get_markets()
    assert info.status is MarketStatus.TRADING


async def test_get_markets_reloads_so_a_halt_is_seen() -> None:
    adapter = make_adapter()
    await adapter.get_markets()
    mocked(adapter._client.load_markets).assert_awaited_with(True)


async def test_unknown_symbol_is_not_found_and_not_requested() -> None:
    adapter = make_adapter()
    adapter._client.fetch_ticker = AsyncMock()
    with pytest.raises(NotFoundException):
        await adapter.get_ticker("BTCUSDT")
    adapter._client.fetch_ticker.assert_not_awaited()


async def test_ticker_uses_exact_decimals_and_utc_times() -> None:
    adapter = make_adapter(MarketType.FUTURES)
    adapter._client.fetch_ticker = AsyncMock(
        return_value={
            "last": 44131.4,
            "bid": None,
            "ask": None,
            "baseVolume": 0.1,
            "timestamp": 1_797_425_646_497,
        }
    )
    ticker = await adapter.get_ticker(PERP)
    assert ticker.last_price == Decimal("44131.4")
    assert ticker.base_volume_24h == Decimal("0.1")  # not 0.1000000000000000055...
    assert ticker.bid_price is None
    assert ticker.exchange_time == datetime(2026, 12, 16, 12, 54, 6, 497000, UTC)
    assert ticker.received_at.tzinfo is UTC


async def test_order_book_keeps_best_prices_first() -> None:
    adapter = make_adapter()
    adapter._client.fetch_order_book = AsyncMock(
        return_value={"bids": [[2.0, 1.5], [1.0, 3.0]], "asks": [[3.0, 0.5]], "timestamp": None}
    )
    book = await adapter.get_order_book(SPOT, depth=5)
    adapter._client.fetch_order_book.assert_awaited_once_with(SPOT, 5)
    assert [level.price for level in book.bids] == [Decimal("2.0"), Decimal("1.0")]
    assert book.asks[0].quantity == Decimal("0.5")
    assert book.exchange_time is None


async def test_ohlcv_converts_rows_and_start_time() -> None:
    adapter = make_adapter()
    adapter._client.fetch_ohlcv = AsyncMock(
        return_value=[[1_797_000_000_000, 1.1, 2.2, 0.5, 1.9, 10.0]]
    )
    since = datetime(2026, 12, 1, tzinfo=UTC)
    [candle] = await adapter.get_ohlcv(SPOT, "1h", since=since, limit=1)
    adapter._client.fetch_ohlcv.assert_awaited_once_with(SPOT, "1h", 1_796_083_200_000, 1)
    assert candle.high == Decimal("2.2")
    assert candle.open_time.tzinfo is UTC


@pytest.mark.parametrize(
    ("timeframe", "limit", "since", "error"),
    [
        ("1h", 1001, None, ExchangeNotSupportedException),
        ("1h", 0, None, ExchangeNotSupportedException),
        ("7m", 10, None, ExchangeNotSupportedException),
        ("1h", 10, datetime(2026, 12, 1), ValueError),
    ],
)
async def test_ohlcv_refuses_requests_it_cannot_answer_in_full(
    timeframe: str, limit: int, since: datetime | None, error: type[Exception]
) -> None:
    adapter = make_adapter()
    adapter._client.fetch_ohlcv = AsyncMock()
    with pytest.raises(error):
        await adapter.get_ohlcv(SPOT, timeframe, since=since, limit=limit)
    adapter._client.fetch_ohlcv.assert_not_awaited()


async def test_balance_leaves_out_empty_assets() -> None:
    adapter = make_adapter()
    adapter._client.fetch_balance = AsyncMock(
        return_value={
            "free": {"USDT": 90.5, "BTC": 0.0},
            "used": {"USDT": 9.5, "BTC": 0.0},
            "total": {"USDT": 100.0, "BTC": 0.0},
        }
    )
    [usdt] = await adapter.get_balance()
    assert (usdt.asset, usdt.free, usdt.used, usdt.total) == (
        "USDT",
        Decimal("90.5"),
        Decimal("9.5"),
        Decimal("100.0"),
    )


async def test_order_request_rejects_floats_and_missing_prices() -> None:
    with pytest.raises(ValidationError):
        limit_order(quantity=0.001)
    with pytest.raises(ValidationError):
        limit_order(price=None)
    with pytest.raises(ValidationError):
        limit_order(type=OrderType.MARKET)  # market order with a price
    with pytest.raises(ValidationError):
        limit_order(client_order_id="has spaces")
    with pytest.raises(ValidationError):
        limit_order(client_order_id="x" * 37)


async def test_place_order_sends_numbers_as_text_with_our_id() -> None:
    adapter = make_adapter()
    adapter._client.create_order = AsyncMock(return_value=ccxt_order())
    order = await adapter.place_order(limit_order(quantity=Decimal("0.00001")))
    adapter._client.create_order.assert_awaited_once_with(
        SPOT, "limit", "buy", "0.00001", "40000.01", {"newClientOrderId": "cid-1"}
    )
    assert order.status is OrderStatus.OPEN
    assert order.client_order_id == "cid-1"
    assert order.quantity == Decimal("0.001")


async def test_futures_reduce_only_is_passed_on() -> None:
    adapter = make_adapter(MarketType.FUTURES)
    adapter._client.create_order = AsyncMock(return_value=ccxt_order(symbol=PERP, type="market"))
    await adapter.place_order(
        limit_order(symbol=PERP, type=OrderType.MARKET, price=None, reduce_only=True)
    )
    sent = mocked(adapter._client.create_order).await_args
    assert sent is not None
    _, _, _, _, price, params = sent.args
    assert price is None
    assert params == {"newClientOrderId": "cid-1", "reduceOnly": True}


async def test_spot_reduce_only_is_refused() -> None:
    adapter = make_adapter()
    adapter._client.create_order = AsyncMock()
    with pytest.raises(ExchangeNotSupportedException):
        await adapter.place_order(limit_order(reduce_only=True))
    adapter._client.create_order.assert_not_awaited()


async def test_live_orders_and_cancels_are_refused_before_any_network_call() -> None:
    adapter = make_adapter(mode=ExchangeMode.LIVE)
    adapter._client.create_order = AsyncMock()
    adapter._client.cancel_order = AsyncMock()
    with pytest.raises(ExchangeNotSupportedException, match="Live trading is turned off"):
        await adapter.place_order(limit_order())
    with pytest.raises(ExchangeNotSupportedException):
        await adapter.cancel_order("cid-1", SPOT)
    mocked(adapter._client.load_markets).assert_not_awaited()
    adapter._client.create_order.assert_not_awaited()
    adapter._client.cancel_order.assert_not_awaited()


@pytest.mark.parametrize(
    "changes",
    [{"quantity": Decimal("0.000015")}, {"price": Decimal("40000.005")}],
)
async def test_values_off_the_step_size_are_rejected_not_rounded(changes: dict) -> None:
    adapter = make_adapter()
    adapter._client.create_order = AsyncMock()
    with pytest.raises(OrderRejectedException, match="multiple of"):
        await adapter.place_order(limit_order(**changes))
    adapter._client.create_order.assert_not_awaited()


@pytest.mark.parametrize(
    "error",
    [
        ccxt.RequestTimeout(f"binance GET {SIGNED_URL} timed out"),
        ccxt.ExchangeNotAvailable("binance 503"),
        ccxt.NetworkError("connection reset"),
        ccxt.BadResponse('binance {"code":-1006,"msg":"Execution status unknown."}'),
        ccxt.ExchangeError("binance something new"),
        ccxt.DuplicateOrderId('binance {"code":-4116,"msg":"clientOrderId is duplicated"}'),
        ccxt.InvalidOrder('binance {"code":-2010,"msg":"Duplicate order sent."}'),
        KeyError("id"),  # the reply could not be read after the order was sent
    ],
)
async def test_unclear_order_failures_are_outcome_unknown_and_not_retried(
    error: Exception,
) -> None:
    adapter = make_adapter()
    adapter._client.create_order = AsyncMock(side_effect=error)
    with pytest.raises(OrderOutcomeUnknownException) as caught:
        await adapter.place_order(limit_order())
    assert caught.value.client_order_id == "cid-1"
    assert "signature" not in caught.value.message
    assert adapter._client.create_order.await_count == 1


@pytest.mark.parametrize(
    ("error", "expected", "text"),
    [
        (
            ccxt.InvalidOrder('binance {"code":-1013,"msg":"Filter failure: NOTIONAL"}'),
            OrderRejectedException,
            "code -1013",
        ),
        (ccxt.InsufficientFunds("binance no money"), OrderRejectedException, "rejected"),
        (ccxt.MarketClosed("binance closed"), OrderRejectedException, "rejected"),
        (
            ccxt.PermissionDenied('binance {"code":-4400,"msg":"only reduceOnly"}'),
            OrderRejectedException,
            "reduce a position",
        ),
        (ccxt.AuthenticationError("binance bad key"), ExchangeAuthException, "keys"),
        (ccxt.DDoSProtection("binance 429"), ExchangeRateLimitException, "rate limit"),
        (ccxt.InvalidNonce("binance clock"), ExchangeUnavailableException, "reached"),
    ],
)
async def test_clear_order_failures_say_the_order_was_not_placed(
    error: Exception, expected: type[Exception], text: str
) -> None:
    adapter = make_adapter()
    adapter._client.create_order = AsyncMock(side_effect=error)
    with pytest.raises(expected, match=text) as caught:
        await adapter.place_order(limit_order())
    assert not isinstance(caught.value, OrderOutcomeUnknownException)


async def test_market_load_failure_is_not_an_unknown_order_outcome() -> None:
    adapter = make_adapter()
    mocked(adapter._client.load_markets).side_effect = ccxt.RequestTimeout("timed out")
    adapter._client.create_order = AsyncMock()
    with pytest.raises(ExchangeUnavailableException):
        await adapter.place_order(limit_order())
    adapter._client.create_order.assert_not_awaited()


@pytest.mark.parametrize(
    ("changes", "status"),
    [
        ({"status": "open", "filled": 0.0}, OrderStatus.OPEN),
        ({"status": "open", "filled": 0.0004}, OrderStatus.PARTIALLY_FILLED),
        ({"status": "closed", "filled": 0.001, "average": 40000.0}, OrderStatus.FILLED),
        ({"status": "canceled"}, OrderStatus.CANCELLED),
        ({"status": "rejected"}, OrderStatus.REJECTED),
        ({"status": "expired"}, OrderStatus.EXPIRED),
        ({"status": "weird"}, OrderStatus.UNKNOWN),
    ],
)
async def test_order_status_is_found_by_our_id(changes: dict, status: OrderStatus) -> None:
    adapter = make_adapter()
    adapter._client.fetch_order = AsyncMock(return_value=ccxt_order(**changes))
    order = await adapter.get_order_status("cid-1", SPOT)
    adapter._client.fetch_order.assert_awaited_once_with(None, SPOT, {"origClientOrderId": "cid-1"})
    assert order.status is status


async def test_order_type_we_cannot_place_is_left_empty() -> None:
    adapter = make_adapter()
    adapter._client.fetch_order = AsyncMock(return_value=ccxt_order(type="stop_loss_limit"))
    assert (await adapter.get_order_status("cid-1", SPOT)).type is None


async def test_cancel_uses_our_id_and_unknown_order_is_not_found() -> None:
    adapter = make_adapter()
    adapter._client.cancel_order = AsyncMock(return_value=ccxt_order(status="canceled"))
    order = await adapter.cancel_order("cid-1", SPOT)
    adapter._client.cancel_order.assert_awaited_once_with(
        None, SPOT, {"origClientOrderId": "cid-1"}
    )
    assert order.status is OrderStatus.CANCELLED

    adapter._client.cancel_order.side_effect = ccxt.OrderNotFound('{"code":-2011}')
    with pytest.raises(NotFoundException):
        await adapter.cancel_order("cid-2", SPOT)


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (ccxt.RateLimitExceeded('binance {"code":-1003}'), ExchangeRateLimitException),
        (ccxt.DDoSProtection("binance 418"), ExchangeRateLimitException),
        (ccxt.RequestTimeout(SIGNED_URL), ExchangeUnavailableException),
        (ccxt.PermissionDenied('binance {"code":-2015}'), ExchangeAuthException),
        (ccxt.BadRequest(SIGNED_URL), ExchangeException),
    ],
)
async def test_read_errors_become_app_errors_without_raw_text(
    error: Exception, expected: type[AppException]
) -> None:
    adapter = make_adapter()
    adapter._client.fetch_balance = AsyncMock(side_effect=error)
    with pytest.raises(expected) as caught:
        await adapter.get_balance()
    assert type(caught.value) is expected
    assert "http" not in caught.value.message
    assert caught.value.__suppress_context__


async def test_rate_limit_is_raised_once_not_retried() -> None:
    adapter = make_adapter()
    adapter._client.fetch_ticker = AsyncMock(side_effect=ccxt.DDoSProtection("binance 429"))
    with pytest.raises(ExchangeRateLimitException):
        await adapter.get_ticker(SPOT)
    assert adapter._client.fetch_ticker.await_count == 1


async def test_spot_has_no_positions() -> None:
    adapter = make_adapter()
    adapter._client.fetch_positions = AsyncMock()
    with pytest.raises(ExchangeNotSupportedException):
        await adapter.get_positions()
    adapter._client.fetch_positions.assert_not_awaited()


async def test_futures_positions_leave_out_closed_ones() -> None:
    adapter = make_adapter(MarketType.FUTURES)
    open_position = {
        "symbol": PERP,
        "side": "long",
        "contracts": 0.002,
        "entryPrice": 44000.1,
        "marginMode": "cross",
        "leverage": None,
        "liquidationPrice": 30000.5,
        "unrealizedPnl": -0.25,
    }
    adapter._client.fetch_positions = AsyncMock(
        return_value=[open_position, open_position | {"contracts": 0.0}]
    )
    [position] = await adapter.get_positions()
    assert position.quantity == Decimal("0.002")
    assert position.leverage is None
    assert position.unrealised_pnl == Decimal("-0.25")


async def test_async_with_closes_the_connection() -> None:
    adapter = make_adapter()
    adapter._client.close = AsyncMock()
    async with adapter:
        pass
    adapter._client.close.assert_awaited_once()
