"""Data passed in and out of every exchange adapter. Nothing here belongs to one exchange."""

from decimal import Decimal
from enum import StrEnum
from typing import Annotated

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator

# strict: floats are rejected, the same rule as the database money columns.
ExactDecimal = Annotated[Decimal, Field(strict=True, allow_inf_nan=False)]
PositiveDecimal = Annotated[Decimal, Field(strict=True, allow_inf_nan=False, gt=0)]


class MarketType(StrEnum):
    SPOT = "spot"
    FUTURES = "futures"


class ExchangeMode(StrEnum):
    """DEMO uses the exchange's pretend-money site. LIVE uses the real one."""

    DEMO = "demo"
    LIVE = "live"


class MarketStatus(StrEnum):
    TRADING = "trading"
    HALTED = "halted"
    REDUCE_ONLY = "reduce_only"  # positions can be closed but not opened


class OrderSide(StrEnum):
    BUY = "buy"
    SELL = "sell"


class OrderType(StrEnum):
    MARKET = "market"
    LIMIT = "limit"


class OrderStatus(StrEnum):
    OPEN = "open"
    PARTIALLY_FILLED = "partially_filled"
    FILLED = "filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"
    EXPIRED = "expired"
    UNKNOWN = "unknown"


class PositionSide(StrEnum):
    LONG = "long"
    SHORT = "short"


class ExchangeModel(BaseModel):
    model_config = ConfigDict(frozen=True)


class MarketCapabilities(ExchangeModel):
    """What one market type (spot or futures) supports on an exchange."""

    # Order types `place_order` accepts today.
    order_types: frozenset[OrderType]
    # What the exchange itself offers. `place_order` can't send these orders yet.
    exchange_supports_stop_loss: bool
    exchange_supports_take_profit: bool
    reports_reduce_only_status: bool
    max_candles_per_request: int
    data_limitations: tuple[str, ...]


class ExchangeCapabilities(ExchangeModel):
    """Capability map of one exchange. A market type that is missing is not supported."""

    exchange: str
    markets: dict[MarketType, MarketCapabilities]


class MarketInfo(ExchangeModel):
    symbol: str
    base_asset: str
    quote_asset: str
    status: MarketStatus
    exchange_status: str | None  # the exchange's own word, e.g. BREAK
    price_step: ExactDecimal | None
    quantity_step: ExactDecimal | None
    min_quantity: ExactDecimal | None
    min_order_value: ExactDecimal | None


class Ticker(ExchangeModel):
    symbol: str
    last_price: ExactDecimal
    bid_price: ExactDecimal | None
    ask_price: ExactDecimal | None
    base_volume_24h: ExactDecimal | None
    exchange_time: AwareDatetime | None
    received_at: AwareDatetime


class OrderBookLevel(ExchangeModel):
    price: ExactDecimal
    quantity: ExactDecimal


class OrderBook(ExchangeModel):
    symbol: str
    bids: tuple[OrderBookLevel, ...]  # best (highest) price first
    asks: tuple[OrderBookLevel, ...]  # best (lowest) price first
    exchange_time: AwareDatetime | None
    received_at: AwareDatetime


class Candle(ExchangeModel):
    open_time: AwareDatetime
    open: ExactDecimal
    high: ExactDecimal
    low: ExactDecimal
    close: ExactDecimal
    volume: ExactDecimal


class Balance(ExchangeModel):
    asset: str
    free: ExactDecimal
    used: ExactDecimal
    total: ExactDecimal


class OrderRequest(ExchangeModel):
    symbol: str
    side: OrderSide
    type: OrderType
    quantity: PositiveDecimal
    price: PositiveDecimal | None = None
    # Our own id for the order, e.g. a UUID. Use a new one for every order: after a timeout
    # it is the only way to find out what happened. Binance spot checks it is unique only
    # among open orders, so a reused id can find an old, finished order.
    client_order_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,36}$")
    reduce_only: bool = False

    @model_validator(mode="after")
    def check_price(self) -> "OrderRequest":
        if (self.type is OrderType.LIMIT) != (self.price is not None):
            raise ValueError("A limit order needs a price; a market order must not have one")
        return self


class Order(ExchangeModel):
    exchange_order_id: str
    client_order_id: str
    symbol: str
    side: OrderSide
    type: OrderType | None  # empty for types we can't place, e.g. a stop order made elsewhere
    quantity: ExactDecimal
    filled_quantity: ExactDecimal
    average_price: ExactDecimal | None
    status: OrderStatus
    exchange_time: AwareDatetime | None


class Position(ExchangeModel):
    symbol: str
    side: PositionSide
    quantity: ExactDecimal
    entry_price: ExactDecimal
    margin_mode: str | None
    leverage: ExactDecimal | None
    liquidation_price: ExactDecimal | None
    unrealised_pnl: ExactDecimal | None
