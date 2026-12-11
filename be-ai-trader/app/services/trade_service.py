from collections.abc import Sequence

from app.core.exceptions import NotFoundException
from app.models.trade import Trade
from app.repositories.trade_repository import TradeRepository
from app.schemas.trade import TradeCreate, TradeUpdate


class TradeService:
    """Business rules for trades. Knows nothing about HTTP."""

    def __init__(self, repository: TradeRepository) -> None:
        self.repository = repository

    async def list_trades(self, skip: int, limit: int) -> Sequence[Trade]:
        return await self.repository.list(skip=skip, limit=limit)

    async def get_trade(self, trade_id: int) -> Trade:
        trade = await self.repository.get_by_id(trade_id)
        if trade is None:
            raise NotFoundException(f"Trade {trade_id} not found")
        return trade

    async def create_trade(self, payload: TradeCreate) -> Trade:
        data = payload.model_dump()
        data["symbol"] = data["symbol"].upper()
        return await self.repository.create(data)

    async def update_trade(self, trade_id: int, payload: TradeUpdate) -> Trade:
        trade = await self.get_trade(trade_id)
        return await self.repository.update(trade, payload.model_dump(exclude_unset=True))

    async def delete_trade(self, trade_id: int) -> None:
        trade = await self.get_trade(trade_id)
        await self.repository.delete(trade)
