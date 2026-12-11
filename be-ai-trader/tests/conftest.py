"""Tests run against the real Postgres database from .env.

Each test runs inside one transaction that is rolled back at the end,
so nothing a test writes is ever saved. Tables must already exist
(run `uv run alembic upgrade head` first).
"""

from collections.abc import AsyncIterator

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool

from app.core.config import settings
from app.db.session import get_db
from app.main import app

# NullPool: a fresh connection per test, since each test gets its own event loop.
engine = create_async_engine(settings.DATABASE_URL, poolclass=NullPool)


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    async with engine.connect() as conn:
        outer = await conn.begin()
        # App commits only release a savepoint; the outer transaction is rolled back below.
        session = AsyncSession(
            bind=conn, join_transaction_mode="create_savepoint", expire_on_commit=False
        )

        async def override_get_db() -> AsyncIterator[AsyncSession]:
            yield session
            await session.commit()

        app.dependency_overrides[get_db] = override_get_db
        try:
            async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
                yield ac
        finally:
            app.dependency_overrides.clear()
            await session.close()
            await outer.rollback()
