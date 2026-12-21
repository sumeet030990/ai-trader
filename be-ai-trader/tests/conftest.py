"""Tests run against the real Postgres database from .env.

Each test runs inside one transaction that is rolled back at the end,
so nothing a test writes is ever saved. Tables must already exist
(run `uv run alembic upgrade head` first).
"""

import os
from collections.abc import AsyncIterator

# Made-up signing key for tests, set before the app reads its settings.
os.environ["JWT_SECRET_KEY"] = "test-only-secret-0123456789abcdef0123456789abcdef"

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import settings
from app.db.session import DB_CONNECT_ARGS, get_db
from app.main import app

# NullPool: a fresh connection per test, since each test gets its own event loop.
engine = create_async_engine(
    settings.DATABASE_URL, connect_args=DB_CONNECT_ARGS, poolclass=NullPool
)


@pytest.fixture
async def db_session() -> AsyncIterator[AsyncSession]:
    async with engine.connect() as conn:
        outer = await conn.begin()
        # Commits only release a savepoint; the outer transaction is rolled back below.
        session = AsyncSession(
            bind=conn, join_transaction_mode="create_savepoint", expire_on_commit=False
        )
        try:
            yield session
        finally:
            await session.close()
            await outer.rollback()


@pytest.fixture
async def client(db_session: AsyncSession) -> AsyncIterator[AsyncClient]:
    async def override_get_db() -> AsyncIterator[AsyncSession]:
        try:
            yield db_session
            await db_session.commit()
        except Exception:
            await db_session.rollback()
            raise

    app.dependency_overrides[get_db] = override_get_db
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
            yield ac
    finally:
        app.dependency_overrides.clear()
