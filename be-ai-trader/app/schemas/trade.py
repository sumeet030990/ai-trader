from datetime import datetime
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class TradeSide(StrEnum):
    BUY = "BUY"
    SELL = "SELL"


class TradeBase(BaseModel):
    symbol: str = Field(min_length=1, max_length=20, examples=["AAPL"])
    side: TradeSide
    quantity: Decimal = Field(gt=0)
    price: Decimal = Field(gt=0)


class TradeCreate(TradeBase):
    pass


class TradeUpdate(BaseModel):
    quantity: Decimal | None = Field(default=None, gt=0)
    price: Decimal | None = Field(default=None, gt=0)


class TradeRead(TradeBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    updated_at: datetime
