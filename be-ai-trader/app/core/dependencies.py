"""Wires the layers together: route -> controller -> service -> repository -> DB session."""

from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.controllers.auth_controller import AuthController
from app.core.config import get_settings
from app.core.exceptions import UnauthorizedException
from app.db.session import get_db
from app.models.user import User
from app.repositories.audit_log_repository import AuditLogRepository
from app.repositories.user_repository import UserRepository
from app.services.audit_service import AuditService
from app.services.auth_service import INVALID_TOKEN, AuthService

DbSession = Annotated[AsyncSession, Depends(get_db)]


def get_audit_service(session: DbSession) -> AuditService:
    return AuditService(AuditLogRepository(session))


AuditServiceDep = Annotated[AuditService, Depends(get_audit_service)]


def get_auth_service(session: DbSession, audit: AuditServiceDep) -> AuthService:
    return AuthService(UserRepository(session), audit, get_settings())


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


def get_auth_controller(service: AuthServiceDep) -> AuthController:
    return AuthController(service)


AuthControllerDep = Annotated[AuthController, Depends(get_auth_controller)]

# auto_error=False: a missing token gets our 401 below, not FastAPI's 403.
_bearer = HTTPBearer(auto_error=False)


async def get_current_user(
    service: AuthServiceDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> User:
    """Add `user: CurrentUser` to a route to require login."""
    if credentials is None:
        raise UnauthorizedException(INVALID_TOKEN)
    return await service.user_from_token(credentials.credentials, "access")


CurrentUser = Annotated[User, Depends(get_current_user)]
