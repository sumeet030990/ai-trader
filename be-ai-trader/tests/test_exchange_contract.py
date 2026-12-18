"""Contract tests: every adapter method against Binance's real endpoints.

Run with `uv run pytest -m network`. Public data uses Binance's live public endpoints and
needs no keys. Balance and positions are read from the real account with BINANCE_API_KEY and
BINANCE_API_SECRET; nothing is placed there. Orders use Binance demo trading (pretend money)
with BINANCE_DEMO_API_KEY and BINANCE_DEMO_API_SECRET. Each group is skipped without its keys.
"""

import uuid
from collections.abc import AsyncIterator
from decimal import ROUND_DOWN, Decimal

import pytest
import pytest_asyncio

from app.core.config import settings
from app.core.exceptions import ExchangeNotSupportedException
from app.exchanges.binance import BinanceAdapter, BinanceCredentials
from app.exchanges.types import (
    ExchangeMode,
    MarketStatus,
    MarketType,
    OrderRequest,
    OrderSide,
    OrderStatus,
    OrderType,
    PositionSide,
)

pytestmark = [pytest.mark.network, pytest.mark.asyncio(loop_scope="module")]

SYMBOLS = {MarketType.SPOT: "BTC/USDT", MarketType.FUTURES: "BTC/USDT:USDT"}
# Raw Binance order types behind the capability map's stop-loss and take-profit flags.
NATIVE_STOP_TYPES = {
    MarketType.SPOT: {"STOP_LOSS_LIMIT", "TAKE_PROFIT_LIMIT"},
    MarketType.FUTURES: {"STOP_MARKET", "TAKE_PROFIT_MARKET"},
}

has_live_keys = bool(
    settings.BINANCE_API_KEY.get_secret_value() and settings.BINANCE_API_SECRET.get_secret_value()
)
needs_live_keys = pytest.mark.skipif(
    not has_live_keys, reason="set BINANCE_API_KEY and BINANCE_API_SECRET to real-account keys"
)
has_demo_keys = bool(
    settings.BINANCE_DEMO_API_KEY.get_secret_value()
    and settings.BINANCE_DEMO_API_SECRET.get_secret_value()
)
needs_demo_keys = pytest.mark.skipif(
    not has_demo_keys,
    reason="set BINANCE_DEMO_API_KEY and BINANCE_DEMO_API_SECRET to Binance demo keys",
)


@pytest_asyncio.fixture(loop_scope="module", scope="module", params=list(MarketType))
async def public(request: pytest.FixtureRequest) -> AsyncIterator[BinanceAdapter]:
    async with BinanceAdapter(request.param, mode=ExchangeMode.LIVE) as adapter:
        yield adapter


@pytest_asyncio.fixture(loop_scope="module", scope="module", params=list(MarketType))
async def live_account(request: pytest.FixtureRequest) -> AsyncIterator[BinanceAdapter]:
    """Real account, read-only use. The adapter refuses orders and cancels in live mode."""
    credentials = BinanceCredentials(
        api_key=settings.BINANCE_API_KEY, api_secret=settings.BINANCE_API_SECRET
    )
    async with BinanceAdapter(
        request.param, mode=ExchangeMode.LIVE, credentials=credentials
    ) as adapter:
        yield adapter


@pytest_asyncio.fixture(loop_scope="module", scope="module", params=list(MarketType))
async def demo(request: pytest.FixtureRequest) -> AsyncIterator[BinanceAdapter]:
    credentials = BinanceCredentials(
        api_key=settings.BINANCE_DEMO_API_KEY, api_secret=settings.BINANCE_DEMO_API_SECRET
    )
    async with BinanceAdapter(
        request.param, mode=ExchangeMode.DEMO, credentials=credentials
    ) as adapter:
        yield adapter


async def test_get_markets(public: BinanceAdapter) -> None:
    markets = {m.symbol: m for m in await public.get_markets()}
    btc = markets[SYMBOLS[public.market_type]]
    assert btc.status is MarketStatus.TRADING
    assert btc.quantity_step and btc.price_step and btc.min_order_value
    assert all(m.status is not MarketStatus.REDUCE_ONLY for m in markets.values())


async def test_capability_map_matches_binance(public: BinanceAdapter) -> None:
    caps = public.capabilities.markets[public.market_type]
    assert public._client.markets is not None
    raw = public._client.markets[SYMBOLS[public.market_type]]["info"]["orderTypes"]
    assert {"LIMIT", "MARKET"} <= set(raw)
    assert caps.exchange_supports_stop_loss == (NATIVE_STOP_TYPES[public.market_type] <= set(raw))


async def test_get_ticker(public: BinanceAdapter) -> None:
    ticker = await public.get_ticker(SYMBOLS[public.market_type])
    assert ticker.last_price > 0
    if public.market_type is MarketType.SPOT:
        assert ticker.bid_price is not None and ticker.ask_price is not None


async def test_get_order_book(public: BinanceAdapter) -> None:
    book = await public.get_order_book(SYMBOLS[public.market_type], depth=5)
    assert 0 < len(book.bids) <= 5 and 0 < len(book.asks) <= 5
    assert book.bids[0].price < book.asks[0].price
    assert book.bids[0].price >= book.bids[-1].price


async def test_get_ohlcv_up_to_the_limit(public: BinanceAdapter) -> None:
    limit = public.capabilities.markets[public.market_type].max_candles_per_request
    candles = await public.get_ohlcv(SYMBOLS[public.market_type], "1m", limit=limit)
    assert len(candles) == limit
    assert candles[0].open_time < candles[-1].open_time
    assert all(c.low <= c.open <= c.high and c.low <= c.close <= c.high for c in candles)


@needs_live_keys
async def test_get_balance(live_account: BinanceAdapter) -> None:
    # A real account may hold nothing, so check the shape, not the amounts.
    balances = await live_account.get_balance()
    assert all(b.total > 0 and b.free >= 0 and b.used >= 0 for b in balances)


@needs_live_keys
async def test_get_positions_read_only(live_account: BinanceAdapter) -> None:
    if live_account.market_type is MarketType.SPOT:
        pytest.skip("spot has no positions")
    positions = await live_account.get_positions()
    assert all(p.quantity > 0 and p.entry_price > 0 for p in positions)


@needs_demo_keys
async def test_limit_order_place_status_cancel(demo: BinanceAdapter) -> None:
    symbol = SYMBOLS[demo.market_type]
    info = next(m for m in await demo.get_markets() if m.symbol == symbol)
    assert info.price_step and info.quantity_step and info.min_order_value
    book = await demo.get_order_book(symbol, depth=5)
    # 3% under the best bid, so it rests on the book instead of filling.
    price = (book.bids[0].price * Decimal("0.97")).quantize(info.price_step, ROUND_DOWN)
    quantity = ((info.min_order_value * 2) / price).quantize(info.quantity_step) + (
        info.quantity_step
    )
    client_order_id = str(uuid.uuid4())
    request = OrderRequest(
        symbol=symbol,
        side=OrderSide.BUY,
        type=OrderType.LIMIT,
        quantity=quantity,
        price=price,
        client_order_id=client_order_id,
    )
    placed = await demo.place_order(request)
    try:
        assert placed.client_order_id == client_order_id
        assert placed.status is OrderStatus.OPEN
        status = await demo.get_order_status(client_order_id, symbol)
        assert status.exchange_order_id == placed.exchange_order_id
    finally:
        cancelled = await demo.cancel_order(client_order_id, symbol)
    assert cancelled.status is OrderStatus.CANCELLED


@needs_demo_keys
async def test_futures_position_open_read_close(demo: BinanceAdapter) -> None:
    if demo.market_type is MarketType.SPOT:
        pytest.skip("spot has no positions")
    symbol = SYMBOLS[demo.market_type]
    if any(p.symbol == symbol for p in await demo.get_positions()):
        pytest.skip(f"demo account already holds a {symbol} position; not touching it")
    info = next(m for m in await demo.get_markets() if m.symbol == symbol)
    assert info.quantity_step and info.min_order_value
    last = (await demo.get_ticker(symbol)).last_price
    quantity = (info.min_order_value * Decimal("1.5") / last).quantize(info.quantity_step) + (
        info.quantity_step
    )

    def market_order(side: OrderSide, reduce_only: bool) -> OrderRequest:
        return OrderRequest(
            symbol=symbol,
            side=side,
            type=OrderType.MARKET,
            quantity=quantity,
            client_order_id=str(uuid.uuid4()),
            reduce_only=reduce_only,
        )

    await demo.place_order(market_order(OrderSide.BUY, reduce_only=False))
    try:
        [position] = [p for p in await demo.get_positions() if p.symbol == symbol]
        assert position.side is PositionSide.LONG
        assert position.quantity == quantity
        assert position.entry_price > 0
    finally:
        await demo.place_order(market_order(OrderSide.SELL, reduce_only=True))
    assert not [p for p in await demo.get_positions() if p.symbol == symbol]


async def test_spot_positions_are_refused(public: BinanceAdapter) -> None:
    if public.market_type is MarketType.FUTURES:
        pytest.skip("covered by the futures position test")
    with pytest.raises(ExchangeNotSupportedException):
        await public.get_positions()
