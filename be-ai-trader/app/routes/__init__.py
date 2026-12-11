from fastapi import APIRouter

from app.routes import health_routes, trade_routes

api_router = APIRouter()
api_router.include_router(health_routes.router)
api_router.include_router(trade_routes.router)
