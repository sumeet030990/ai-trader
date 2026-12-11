from collections.abc import Sequence

from sqlalchemy import select

from app.models.trade import Trade
from app.repositories.base_repository import BaseRepository


class TradeRepository(BaseRepository[Trade]):
    model = Trade

    async def list_by_symbol(self, symbol: str) -> Sequence[Trade]:
        result = await self.session.execute(select(Trade).where(Trade.symbol == symbol))
        return result.scalars().all()
