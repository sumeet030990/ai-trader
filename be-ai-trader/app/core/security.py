"""Password hashing and login tokens (JWT, signed with HS256)."""

import uuid
from datetime import UTC, datetime, timedelta
from typing import Literal

import jwt
from pwdlib import PasswordHash

from app.core.config import settings

TokenType = Literal["access", "refresh"]

_ALGORITHM = "HS256"
_password_hash = PasswordHash.recommended()  # argon2
_DUMMY_HASH = _password_hash.hash("not-a-password")


def hash_password(password: str) -> str:
    return _password_hash.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return _password_hash.verify(password, password_hash)


def burn_password_check_time() -> None:
    """Spend the time of one password check, so a login for an unknown email takes as long
    as a wrong password. Otherwise the response time shows which emails have accounts."""
    _password_hash.verify("not-a-password", _DUMMY_HASH)


def _secret() -> str:
    secret = settings.JWT_SECRET_KEY.get_secret_value()
    if not secret:
        raise RuntimeError("JWT_SECRET_KEY is not set; add it to the environment")
    return secret


def create_token(user_id: uuid.UUID, token_type: TokenType) -> str:
    now = datetime.now(UTC)
    lifetime = (
        timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        if token_type == "access"
        else timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    )
    payload = {
        "sub": str(user_id),
        "type": token_type,
        "iat": now,
        "exp": now + lifetime,
        "jti": uuid.uuid4().hex,
    }
    return jwt.encode(payload, _secret(), algorithm=_ALGORITHM)


def read_token(token: str, token_type: TokenType) -> uuid.UUID | None:
    """Return the user id in a valid token of the given type, or None.

    None covers a bad signature, an expired token and the wrong token type.
    """
    try:
        payload = jwt.decode(
            token,
            _secret(),
            algorithms=[_ALGORITHM],
            options={"require": ["sub", "type", "exp", "iat"]},
        )
        if payload["type"] != token_type:
            return None
        return uuid.UUID(payload["sub"])
    except (jwt.InvalidTokenError, ValueError):
        return None
