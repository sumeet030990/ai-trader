from app.schemas.trade import TradeCreate, TradeRead, TradeUpdate
from app.services.trade_service import TradeService


class TradeController:
    """Turns HTTP input into service calls and service results into response schemas."""

    def __init__(self, service: TradeService) -> None:
        self.service = service

    async def list_trades(self, skip: int, limit: int) -> list[TradeRead]:
        trades = await self.service.list_trades(skip, limit)
        return [TradeRead.model_validate(t) for t in trades]

    async def get_trade(self, trade_id: int) -> TradeRead:
        return TradeRead.model_validate(await self.service.get_trade(trade_id))

    async def create_trade(self, payload: TradeCreate) -> TradeRead:
        return TradeRead.model_validate(await self.service.create_trade(payload))

    async def update_trade(self, trade_id: int, payload: TradeUpdate) -> TradeRead:
        return TradeRead.model_validate(await self.service.update_trade(trade_id, payload))

    async def delete_trade(self, trade_id: int) -> None:
        await self.service.delete_trade(trade_id)
