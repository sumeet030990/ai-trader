"""Wires the layers together: route -> controller -> service -> repository -> DB session."""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.controllers.trade_controller import TradeController
from app.db.session import get_db
from app.repositories.trade_repository import TradeRepository
from app.services.trade_service import TradeService

DbSession = Annotated[AsyncSession, Depends(get_db)]


def get_trade_repository(session: DbSession) -> TradeRepository:
    return TradeRepository(session)


def get_trade_service(
    repository: Annotated[TradeRepository, Depends(get_trade_repository)],
) -> TradeService:
    return TradeService(repository)


def get_trade_controller(
    service: Annotated[TradeService, Depends(get_trade_service)],
) -> TradeController:
    return TradeController(service)
