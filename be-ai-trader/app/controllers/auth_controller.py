from app.models.user import User
from app.schemas.auth import (
    AccessTokenResponse,
    LoginRequest,
    RefreshRequest,
    RegisterRequest,
    TokenPairResponse,
    UserResponse,
)
from app.services.auth_service import AuthService


class AuthController:
    def __init__(self, service: AuthService) -> None:
        self.service = service

    def _token_pair(self, user: User) -> TokenPairResponse:
        return TokenPairResponse(
            access_token=self.service.access_token(user.id),
            refresh_token=self.service.refresh_token(user.id),
        )

    async def register(self, body: RegisterRequest) -> TokenPairResponse:
        # Registering also logs the trader in.
        return self._token_pair(await self.service.register(body.email, body.password))

    async def login(self, body: LoginRequest) -> TokenPairResponse:
        return self._token_pair(await self.service.login(body.email, body.password))

    async def refresh(self, body: RefreshRequest) -> AccessTokenResponse:
        user = await self.service.user_from_token(body.refresh_token, "refresh")
        return AccessTokenResponse(access_token=self.service.access_token(user.id))

    @staticmethod
    def me(user: User) -> UserResponse:
        return UserResponse.model_validate(user)
