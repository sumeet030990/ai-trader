"""Register, log in, refresh the session and read the logged-in user (ticket 1.5)."""

import uuid
from datetime import UTC, datetime, timedelta

import jwt
import pytest
from sqlalchemy import select

from app.core.config import settings
from app.models.audit_log import AuditLog
from app.models.user import User

EMAIL = "test.trader@example.com"
PASSWORD = "correct-horse-battery"


@pytest.fixture
def registration_on(monkeypatch):
    monkeypatch.setattr(settings, "ALLOW_REGISTRATION", True)


@pytest.fixture
async def tokens(client, registration_on):
    res = await client.post("/api/auth/register", json={"email": EMAIL, "password": PASSWORD})
    assert res.status_code == 201
    return res.json()


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


# --- Register ---


async def test_register_creates_user_with_hashed_password(client, db_session, tokens):
    user = await db_session.scalar(select(User).where(User.email == EMAIL))
    assert user is not None
    assert PASSWORD not in user.password_hash
    assert user.password_hash.startswith("$argon2")
    # Registering also logs the trader in.
    assert tokens["access_token"] and tokens["refresh_token"]
    assert tokens["token_type"] == "bearer"


async def test_register_writes_an_audit_row_without_the_password(db_session, tokens):
    row = await db_session.scalar(select(AuditLog).where(AuditLog.action == "user.registered"))
    assert row is not None and row.user_id is not None
    assert PASSWORD not in str(row.details)


@pytest.mark.parametrize("email", [EMAIL, EMAIL.upper()], ids=["same", "other-case"])
async def test_register_refuses_an_email_already_used(client, tokens, email):
    res = await client.post("/api/auth/register", json={"email": email, "password": PASSWORD})
    assert res.status_code == 409
    assert res.json()["detail"] == "Email is already registered"


async def test_register_refused_when_registration_is_off(client, db_session, monkeypatch):
    monkeypatch.setattr(settings, "ALLOW_REGISTRATION", False)
    res = await client.post("/api/auth/register", json={"email": EMAIL, "password": PASSWORD})
    assert res.status_code == 403
    assert res.json()["detail"] == "Registration is turned off"
    assert await db_session.scalar(select(User).where(User.email == EMAIL)) is None


@pytest.mark.parametrize(
    "body",
    [
        {"email": "not-an-email", "password": PASSWORD},
        {"email": EMAIL, "password": "short"},
        {"email": EMAIL, "password": "x" * 129},
        {"email": EMAIL},
    ],
    ids=["bad-email", "short-password", "long-password", "no-password"],
)
async def test_register_rejects_invalid_input(client, registration_on, body):
    res = await client.post("/api/auth/register", json=body)
    assert res.status_code == 422


# --- Login ---


async def test_login_returns_access_and_refresh_tokens(client, tokens):
    res = await client.post("/api/auth/login", json={"email": EMAIL, "password": PASSWORD})
    assert res.status_code == 200
    body = res.json()
    assert body["access_token"] and body["refresh_token"]
    me = await client.get("/api/auth/me", headers=bearer(body["access_token"]))
    assert me.status_code == 200


async def test_login_ignores_email_case(client, tokens):
    res = await client.post("/api/auth/login", json={"email": EMAIL.upper(), "password": PASSWORD})
    assert res.status_code == 200


@pytest.mark.parametrize(
    "body",
    [
        {"email": EMAIL, "password": "wrong-password"},
        {"email": "nobody@example.com", "password": PASSWORD},
    ],
    ids=["wrong-password", "unknown-email"],
)
async def test_login_refuses_bad_credentials_with_one_message(client, tokens, body):
    res = await client.post("/api/auth/login", json=body)
    assert res.status_code == 401
    assert res.json()["detail"] == "Incorrect email or password"
    assert res.headers["www-authenticate"] == "Bearer"


# --- Refresh ---


async def test_refresh_returns_a_new_working_access_token(client, tokens):
    res = await client.post("/api/auth/refresh", json={"refresh_token": tokens["refresh_token"]})
    assert res.status_code == 200
    new_access = res.json()["access_token"]
    assert new_access != tokens["access_token"]
    me = await client.get("/api/auth/me", headers=bearer(new_access))
    assert me.status_code == 200


@pytest.mark.parametrize("which", ["access", "garbage"])
async def test_refresh_refuses_anything_but_a_valid_refresh_token(client, tokens, which):
    token = tokens["access_token"] if which == "access" else "not.a.token"
    res = await client.post("/api/auth/refresh", json={"refresh_token": token})
    assert res.status_code == 401


# --- Me ---


async def test_me_returns_the_current_user(client, tokens):
    res = await client.get("/api/auth/me", headers=bearer(tokens["access_token"]))
    assert res.status_code == 200
    body = res.json()
    assert body["email"] == EMAIL
    assert set(body) == {"id", "email", "created_at"}  # never the password hash


def signed(payload: dict) -> str:
    return jwt.encode(payload, settings.JWT_SECRET_KEY.get_secret_value(), algorithm="HS256")


async def test_me_refuses_requests_without_a_valid_access_token(client, db_session, tokens):
    user = await db_session.scalar(select(User).where(User.email == EMAIL))
    past = datetime.now(UTC) - timedelta(hours=1)
    expired = signed(
        {"sub": str(user.id), "type": "access", "iat": past, "exp": past + timedelta(minutes=1)}
    )
    soon = datetime.now(UTC) + timedelta(minutes=5)
    unknown_user = signed(
        {"sub": str(uuid.uuid4()), "type": "access", "iat": datetime.now(UTC), "exp": soon}
    )
    wrong_key = jwt.encode(
        {"sub": str(user.id), "type": "access", "iat": datetime.now(UTC), "exp": soon},
        "some-other-secret-0123456789abcdef0123456789",
        algorithm="HS256",
    )
    cases = {
        "no header": {},
        "not bearer": {"Authorization": f"Basic {tokens['access_token']}"},
        "refresh token": bearer(tokens["refresh_token"]),
        "expired": bearer(expired),
        "unknown user": bearer(unknown_user),
        "wrong key": bearer(wrong_key),
        "garbage": bearer("not.a.token"),
    }
    for name, headers in cases.items():
        res = await client.get("/api/auth/me", headers=headers)
        assert res.status_code == 401, name
        assert res.headers["www-authenticate"] == "Bearer", name
