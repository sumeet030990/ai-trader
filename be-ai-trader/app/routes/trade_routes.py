from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from app.controllers.trade_controller import TradeController
from app.core.dependencies import get_trade_controller
from app.schemas.trade import TradeCreate, TradeRead, TradeUpdate

router = APIRouter(prefix="/trades", tags=["Trades"])

Controller = Annotated[TradeController, Depends(get_trade_controller)]


@router.get("", response_model=list[TradeRead])
async def list_trades(
    controller: Controller,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
):
    return await controller.list_trades(skip, limit)


@router.get("/{trade_id}", response_model=TradeRead)
async def get_trade(trade_id: int, controller: Controller):
    return await controller.get_trade(trade_id)


@router.post("", response_model=TradeRead, status_code=status.HTTP_201_CREATED)
async def create_trade(payload: TradeCreate, controller: Controller):
    return await controller.create_trade(payload)


@router.patch("/{trade_id}", response_model=TradeRead)
async def update_trade(trade_id: int, payload: TradeUpdate, controller: Controller):
    return await controller.update_trade(trade_id, payload)


@router.delete("/{trade_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_trade(trade_id: int, controller: Controller) -> None:
    await controller.delete_trade(trade_id)
