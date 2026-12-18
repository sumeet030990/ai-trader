from abc import ABC, abstractmethod
from datetime import datetime
from types import TracebackType
from typing import Self

from app.exchanges.types import (
    Balance,
    Candle,
    ExchangeCapabilities,
    MarketInfo,
    Order,
    OrderBook,
    OrderRequest,
    Position,
    Ticker,
)


class ExchangeAdapter(ABC):
    """The one way the app talks to an exchange. Each adapter covers one market type.

    Symbols look like `BTC/USDT` for spot and `BTC/USDT:USDT` for USDT-margined futures.
    Errors are the exchange types in `app/core/exceptions.py`.
    Use it with `async with`, or call `close()` when done.
    """

    capabilities: ExchangeCapabilities

    @abstractmethod
    async def get_markets(self) -> list[MarketInfo]:
        """All pairs with their current status and order rules, fetched fresh each time."""

    @abstractmethod
    async def get_ticker(self, symbol: str) -> Ticker: ...

    @abstractmethod
    async def get_order_book(self, symbol: str, depth: int = 100) -> OrderBook: ...

    @abstractmethod
    async def get_ohlcv(
        self,
        symbol: str,
        timeframe: str,
        *,
        since: datetime | None = None,
        limit: int = 500,
    ) -> list[Candle]:
        """Candles, oldest first. The newest one may still be forming."""

    @abstractmethod
    async def get_balance(self) -> list[Balance]:
        """Assets the account holds. Assets with a zero balance are left out."""

    @abstractmethod
    async def place_order(self, order: OrderRequest) -> Order:
        """Send one order, once. It is never retried here.

        `OrderOutcomeUnknownException` means the order may exist. Call `get_order_status`
        before sending it again.
        """

    @abstractmethod
    async def cancel_order(self, client_order_id: str, symbol: str) -> Order: ...

    @abstractmethod
    async def get_order_status(self, client_order_id: str, symbol: str) -> Order: ...

    @abstractmethod
    async def get_positions(self) -> list[Position]:
        """Open futures positions. Spot has none, so spot adapters refuse this call."""

    @abstractmethod
    async def close(self) -> None:
        """Close network connections."""

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        await self.close()
