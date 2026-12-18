"""Binance adapter: spot and USDⓈ-M (USDT-margined) futures, through the CCXT library."""

import logging
import re
from collections.abc import Awaitable, Mapping, Sequence
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any, cast

import ccxt.async_support as ccxt
from ccxt.base.types import ConstructorArgs, Num
from pydantic import BaseModel, ConfigDict, SecretStr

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
from app.exchanges.base import ExchangeAdapter
from app.exchanges.types import (
    Balance,
    Candle,
    ExchangeCapabilities,
    ExchangeMode,
    MarketCapabilities,
    MarketInfo,
    MarketStatus,
    MarketType,
    Order,
    OrderBook,
    OrderBookLevel,
    OrderRequest,
    OrderStatus,
    OrderType,
    Position,
    PositionSide,
    Ticker,
)

logger = logging.getLogger(__name__)

# At DEBUG level CCXT logs request headers, which hold the API key.
logging.getLogger("ccxt").setLevel(logging.INFO)

_SHARED_LIMITATIONS = (
    "The newest candle may still be forming, so its values can change.",
    "Volume alone does not show whether buyers or sellers were in control.",
    "Numbers are exact to 15 significant digits, because CCXT reads them as floats.",
    "Demo prices, volume and order books can differ from the live market.",
)

BINANCE_CAPABILITIES = ExchangeCapabilities(
    exchange="binance",
    markets={
        MarketType.SPOT: MarketCapabilities(
            order_types=frozenset({OrderType.MARKET, OrderType.LIMIT}),
            exchange_supports_stop_loss=True,
            exchange_supports_take_profit=True,
            reports_reduce_only_status=False,
            max_candles_per_request=1000,
            data_limitations=_SHARED_LIMITATIONS,
        ),
        MarketType.FUTURES: MarketCapabilities(
            order_types=frozenset({OrderType.MARKET, OrderType.LIMIT}),
            exchange_supports_stop_loss=True,
            exchange_supports_take_profit=True,
            reports_reduce_only_status=False,
            max_candles_per_request=1000,  # CCXT's cap
            data_limitations=(
                *_SHARED_LIMITATIONS,
                "The ticker has no bid or ask price. Use the order book for those.",
                "Market data does not show a reduce-only state. It is only known when Binance "
                "refuses an order with code -4105, -4400 or -4401.",
                "Only one-way position mode is supported, not hedge mode.",
            ),
        ),
    },
)

_ORDER_STATUSES = {
    "open": OrderStatus.OPEN,
    "canceling": OrderStatus.OPEN,
    "closed": OrderStatus.FILLED,
    "canceled": OrderStatus.CANCELLED,
    "rejected": OrderStatus.REJECTED,
    "expired": OrderStatus.EXPIRED,
}

# Errors that prove Binance did not accept a new order. Anything else leaves the outcome unknown.
_ORDER_NOT_PLACED = (
    ccxt.InvalidOrder,
    ccxt.InsufficientFunds,
    ccxt.BadRequest,
    ccxt.OperationRejected,
    ccxt.AuthenticationError,
    ccxt.RateLimitExceeded,
    ccxt.DDoSProtection,
    ccxt.InvalidNonce,
)
_REDUCE_ONLY_CODES = {"-4105", "-4400", "-4401"}


class BinanceCredentials(BaseModel):
    model_config = ConfigDict(frozen=True)

    api_key: SecretStr
    api_secret: SecretStr


class BinanceAdapter(ExchangeAdapter):
    """Public data needs no credentials. Balance, orders and positions do.

    CCXT waits before each call to stay inside Binance's rate limit. That limit is per IP
    address, but the waiting is per adapter: reuse one adapter instead of making many.
    """

    capabilities = BINANCE_CAPABILITIES

    def __init__(
        self,
        market_type: MarketType,
        *,
        mode: ExchangeMode,
        credentials: BinanceCredentials | None = None,
    ) -> None:
        self.market_type = market_type
        self.mode = mode
        is_spot = market_type is MarketType.SPOT
        config: ConstructorArgs = {
            "enableRateLimit": True,
            "options": {
                "fetchMarkets": {"types": ["spot" if is_spot else "linear"]},
                # Both make extra private calls that we don't need.
                "fetchCurrencies": False,
                "fetchMargins": False,
                "maxRetriesOnFailure": 0,
                "adjustForTimeDifference": credentials is not None,
            },
        }
        if is_spot:
            # Half of Binance's limit. CCXT's default (50 ms) can use all of it.
            config["rateLimit"] = 100
        if credentials is not None:
            config["apiKey"] = credentials.api_key.get_secret_value()
            config["secret"] = credentials.api_secret.get_secret_value()
        self._client = ccxt.binance(config) if is_spot else ccxt.binanceusdm(config)
        if mode is ExchangeMode.DEMO:
            self._client.enable_demo_trading(True)

    async def close(self) -> None:
        await self._client.close()

    async def get_markets(self) -> list[MarketInfo]:
        # reload: CCXT keeps the first answer, which would hide a halt.
        markets = await _call(self._client.load_markets(True))
        return [_to_market_info(market) for market in markets.values()]

    async def get_ticker(self, symbol: str) -> Ticker:
        await self._get_market(symbol)
        ticker = await _call(self._client.fetch_ticker(symbol))
        return Ticker(
            symbol=symbol,
            last_price=_exact(ticker["last"], "last price"),
            bid_price=_decimal(ticker["bid"]),
            ask_price=_decimal(ticker["ask"]),
            base_volume_24h=_decimal(ticker["baseVolume"]),
            exchange_time=_utc(ticker["timestamp"]),
            received_at=datetime.now(UTC),
        )

    async def get_order_book(self, symbol: str, depth: int = 100) -> OrderBook:
        """Futures accept only these depths: 5, 10, 20, 50, 100, 500, 1000."""
        await self._get_market(symbol)
        book = await _call(self._client.fetch_order_book(symbol, depth))
        return OrderBook(
            symbol=symbol,
            bids=_to_levels(book["bids"]),
            asks=_to_levels(book["asks"]),
            exchange_time=_utc(book["timestamp"]),
            received_at=datetime.now(UTC),
        )

    async def get_ohlcv(
        self,
        symbol: str,
        timeframe: str,
        *,
        since: datetime | None = None,
        limit: int = 500,
    ) -> list[Candle]:
        max_limit = self.capabilities.markets[self.market_type].max_candles_per_request
        if not 1 <= limit <= max_limit:
            raise ExchangeNotSupportedException(f"Ask for 1 to {max_limit} candles at a time")
        if timeframe not in self._client.timeframes:
            raise ExchangeNotSupportedException(f"Binance has no {timeframe} candles")
        if since is not None and since.utcoffset() is None:
            raise ValueError("Time has no time zone; use datetime.now(UTC)")
        await self._get_market(symbol)
        since_ms = None if since is None else int(since.timestamp() * 1000)
        rows = await _call(self._client.fetch_ohlcv(symbol, timeframe, since_ms, limit))
        return [
            Candle(
                open_time=_exact_utc(row[0], "candle time"),
                open=_exact(row[1], "open price"),
                high=_exact(row[2], "high price"),
                low=_exact(row[3], "low price"),
                close=_exact(row[4], "close price"),
                volume=_exact(row[5], "volume"),
            )
            for row in rows
        ]

    async def get_balance(self) -> list[Balance]:
        balance = await _call(self._client.fetch_balance())
        return [
            Balance(
                asset=asset,
                free=_exact(balance["free"][asset], f"free {asset}"),
                used=_exact(balance["used"][asset], f"used {asset}"),
                total=_exact(balance["total"][asset], f"total {asset}"),
            )
            for asset in balance["total"]
            if balance["total"][asset]
        ]

    async def place_order(self, order: OrderRequest) -> Order:
        self._refuse_live_changes()
        if order.reduce_only and self.market_type is MarketType.SPOT:
            raise ExchangeNotSupportedException("Spot orders can't be reduce-only")
        # Loaded first, so a failure here is not mistaken for an unknown order outcome.
        market = await self._get_market(order.symbol)
        # CCXT would quietly round these instead.
        _check_step("Quantity", order.quantity, market["precision"]["amount"])
        if order.price is not None:
            _check_step("Price", order.price, market["precision"]["price"])

        params: dict[str, Any] = {"newClientOrderId": order.client_order_id}
        if order.reduce_only:
            params["reduceOnly"] = True
        try:
            # Numbers go as text: CCXT can lose digits from floats and ignores some Decimals.
            placed = await self._client.create_order(
                order.symbol,
                order.type.value,
                order.side.value,
                cast(float, f"{order.quantity:f}"),  # CCXT's type says float; text works
                None if order.price is None else f"{order.price:f}",
                params,
            )
            return _to_order(placed)
        except Exception as exc:
            raise _to_place_order_error(exc, order.client_order_id) from None

    async def cancel_order(self, client_order_id: str, symbol: str) -> Order:
        self._refuse_live_changes()
        await self._get_market(symbol)
        params = {"origClientOrderId": client_order_id}
        # No exchange id: CCXT finds the order by the client id in params.
        no_id = cast(str, None)
        return _to_order(await _call(self._client.cancel_order(no_id, symbol, params)))

    async def get_order_status(self, client_order_id: str, symbol: str) -> Order:
        await self._get_market(symbol)
        params = {"origClientOrderId": client_order_id}
        no_id = cast(str, None)  # see cancel_order
        return _to_order(await _call(self._client.fetch_order(no_id, symbol, params)))

    async def get_positions(self) -> list[Position]:
        if self.market_type is MarketType.SPOT:
            raise ExchangeNotSupportedException("Spot accounts have no positions")
        positions = await _call(self._client.fetch_positions())
        return [
            Position(
                symbol=_present(position["symbol"], "position symbol"),
                side=PositionSide(position["side"]),
                quantity=_exact(position["contracts"], "position size"),
                entry_price=_exact(position["entryPrice"], "entry price"),
                margin_mode=position["marginMode"],
                leverage=_decimal(position["leverage"]),
                liquidation_price=_decimal(position["liquidationPrice"]),
                unrealised_pnl=_decimal(position["unrealizedPnl"]),
            )
            for position in positions
            if position["contracts"]
        ]

    def _refuse_live_changes(self) -> None:
        # Ticket 11.3 removes this, behind the live trading gate.
        if self.mode is ExchangeMode.LIVE:
            raise ExchangeNotSupportedException("Live trading is turned off")

    async def _get_market(self, symbol: str) -> dict[str, Any]:
        # Exact match only: CCXT also accepts other spellings, which could pick another market.
        market = (await _call(self._client.load_markets())).get(symbol)
        if market is None:
            raise NotFoundException(f"Binance {self.market_type} has no market {symbol}")
        return market


async def _call[T](request: Awaitable[T]) -> T:
    """Run a CCXT call and turn its errors into ours."""
    try:
        return await request
    except ccxt.BaseError as exc:
        # `from None`: CCXT error text can hold signed URLs, so keep it out of logs.
        raise _to_app_error(exc) from None


def _error_code(exc: Exception) -> str | None:
    match = re.search(r'"code"\s*:\s*(-?\d+)', str(exc))
    return match.group(1) if match else None


def _with_code(message: str, exc: Exception) -> str:
    code = _error_code(exc)
    return f"{message} (Binance code {code})" if code else message


def _to_app_error(exc: Exception) -> AppException:
    # Order matters: CCXT's rate limit errors are also network errors.
    if isinstance(exc, ccxt.RateLimitExceeded | ccxt.DDoSProtection):
        return ExchangeRateLimitException(
            _with_code("Binance rate limit reached. Wait before trying again", exc)
        )
    if isinstance(exc, ccxt.OrderNotFound):
        return NotFoundException("Binance has no such open or recent order")
    if isinstance(exc, ccxt.AuthenticationError):
        return ExchangeAuthException(
            _with_code("Binance API keys are missing, wrong or not allowed to do this", exc)
        )
    if isinstance(exc, ccxt.OperationFailed):
        return ExchangeUnavailableException(_with_code("Binance can't be reached right now", exc))
    return ExchangeException(_with_code("Binance returned an error", exc))


def _to_place_order_error(exc: Exception, client_order_id: str) -> AppException:
    # A repeated id means an earlier order exists, so it must be looked up, not sent again.
    is_duplicate = isinstance(exc, ccxt.DuplicateOrderId) or "duplicate order" in str(exc).lower()
    if is_duplicate or not isinstance(exc, _ORDER_NOT_PLACED):
        logger.warning("Order %s outcome unknown: %s", client_order_id, type(exc).__name__)
        return OrderOutcomeUnknownException(
            _with_code("The order may have been placed. Check its status before retrying", exc),
            client_order_id,
        )
    if _error_code(exc) in _REDUCE_ONLY_CODES:
        return OrderRejectedException(
            _with_code("Binance only allows orders that reduce a position right now", exc)
        )
    if isinstance(
        exc,
        ccxt.AuthenticationError | ccxt.RateLimitExceeded | ccxt.DDoSProtection | ccxt.InvalidNonce,
    ):
        return _to_app_error(exc)
    return OrderRejectedException(_with_code("Binance rejected the order", exc))


def _check_step(name: str, value: Decimal, step: Num) -> None:
    exact_step = _decimal(step)
    if exact_step is not None and value % exact_step != 0:
        raise OrderRejectedException(f"{name} must be a multiple of {exact_step:f}")


def _decimal(value: Num) -> Decimal | None:
    # Through text, because Decimal(0.1) is not exactly 0.1.
    return None if value is None else Decimal(str(value))


def _present[T](value: T | None, name: str) -> T:
    """For values our models require: a gap is Binance's fault, so say so clearly."""
    if value is None:
        raise ExchangeException(f"Binance sent no {name}")
    return value


def _exact(value: Num, name: str) -> Decimal:
    return _present(_decimal(value), name)


def _utc(milliseconds: int | None) -> datetime | None:
    return None if milliseconds is None else datetime.fromtimestamp(milliseconds / 1000, UTC)


def _exact_utc(milliseconds: int | None, name: str) -> datetime:
    return _present(_utc(milliseconds), name)


def _to_levels(rows: Sequence[Sequence[Num]]) -> tuple[OrderBookLevel, ...]:
    return tuple(
        OrderBookLevel(price=_exact(r[0], "order book price"), quantity=_exact(r[1], "quantity"))
        for r in rows
    )


def _to_market_info(market: Mapping[str, Any]) -> MarketInfo:
    # Futures use `contractStatus` in some replies and `status` in others.
    raw_status = market["info"].get("status") or market["info"].get("contractStatus")
    return MarketInfo(
        symbol=market["symbol"],
        base_asset=market["base"],
        quote_asset=market["quote"],
        # Only TRADING is open. Any other or new value counts as halted, to be safe.
        status=MarketStatus.TRADING if raw_status == "TRADING" else MarketStatus.HALTED,
        exchange_status=raw_status,
        price_step=_decimal(market["precision"]["price"]),
        quantity_step=_decimal(market["precision"]["amount"]),
        min_quantity=_decimal(market["limits"]["amount"]["min"]),
        min_order_value=_decimal(market["limits"]["cost"]["min"]),
    )


def _to_order(order: Mapping[str, Any]) -> Order:
    filled = _decimal(order["filled"]) or Decimal(0)
    status = _ORDER_STATUSES.get(order["status"], OrderStatus.UNKNOWN)
    # CCXT reports a partly filled order as plain "open".
    if status is OrderStatus.OPEN and filled > 0:
        status = OrderStatus.PARTIALLY_FILLED
    return Order(
        exchange_order_id=order["id"],
        client_order_id=order["clientOrderId"],
        symbol=order["symbol"],
        side=order["side"],
        type=order["type"] if order["type"] in set(OrderType) else None,
        quantity=_exact(order["amount"], "order quantity"),
        filled_quantity=filled,
        average_price=_decimal(order["average"]),
        status=status,
        exchange_time=_utc(order["timestamp"]),
    )
