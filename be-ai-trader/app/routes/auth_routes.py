from fastapi import APIRouter, status

from app.core.dependencies import AuthControllerDep, CurrentUser
from app.schemas.auth import (
    AccessTokenResponse,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenPairResponse,
    UserResponse,
)

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(body: RegisterRequest, controller: AuthControllerDep) -> TokenPairResponse:
    return await controller.register(body)


@router.post("/login")
async def login(body: LoginRequest, controller: AuthControllerDep) -> TokenPairResponse:
    return await controller.login(body)


@router.post("/refresh")
async def refresh(body: RefreshRequest, controller: AuthControllerDep) -> AccessTokenResponse:
    return await controller.refresh(body)


@router.get("/me")
async def me(user: CurrentUser, controller: AuthControllerDep) -> UserResponse:
    return controller.me(user)
