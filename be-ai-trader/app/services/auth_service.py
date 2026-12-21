import logging
import uuid

from app.core import security
from app.core.config import Settings
from app.core.exceptions import ConflictException, ForbiddenException, UnauthorizedException
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.services.audit_service import AuditService

logger = logging.getLogger(__name__)

INVALID_LOGIN = "Incorrect email or password"
INVALID_TOKEN = "Not logged in or the session has expired"


class AuthService:
    def __init__(self, repository: UserRepository, audit: AuditService, settings: Settings) -> None:
        self.repository = repository
        self.audit = audit
        self.settings = settings

    async def register(self, email: str, password: str) -> User:
        if not self.settings.ALLOW_REGISTRATION:
            raise ForbiddenException("Registration is turned off")
        email = email.lower()
        if await self.repository.get_by_email(email):
            raise ConflictException("Email is already registered")
        user = await self.repository.create_if_email_free(email, security.hash_password(password))
        if user is None:
            raise ConflictException("Email is already registered")
        await self.audit.record(action="user.registered", user_id=user.id)
        return user

    async def login(self, email: str, password: str) -> User:
        user = await self.repository.get_by_email(email.lower())
        if user is None:
            security.burn_password_check_time()
        elif security.verify_password(password, user.password_hash):
            return user
        logger.warning("Failed login attempt")  # no email: logs must not hold personal data
        raise UnauthorizedException(INVALID_LOGIN)

    async def user_from_token(self, token: str, token_type: security.TokenType) -> User:
        """Return the user a valid token belongs to, or raise 401."""
        user_id = security.read_token(token, token_type)
        user = await self.repository.get_by_id(user_id) if user_id else None
        if user is None:
            raise UnauthorizedException(INVALID_TOKEN)
        return user

    @staticmethod
    def access_token(user_id: uuid.UUID) -> str:
        return security.create_token(user_id, "access")

    @staticmethod
    def refresh_token(user_id: uuid.UUID) -> str:
        return security.create_token(user_id, "refresh")
