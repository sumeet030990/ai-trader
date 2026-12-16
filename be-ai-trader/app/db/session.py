import logging
from collections.abc import AsyncGenerator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings

logger = logging.getLogger(__name__)

# Run every connection in UTC, so SQL dates and day boundaries are UTC too.
DB_CONNECT_ARGS = {"server_settings": {"timezone": "UTC"}}

engine = create_async_engine(
    settings.DATABASE_URL,
    connect_args=DB_CONNECT_ARGS,
    echo=settings.DB_ECHO,
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    pool_pre_ping=True,  # drop dead connections before use
)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_db() -> AsyncGenerator[AsyncSession]:
    """One DB session per request. Commits on success, rolls back on error."""
    async with SessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def check_db_connection() -> None:
    """Run a tiny query at startup and log whether the database is reachable."""
    target = f"{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}"
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        logger.info("Connected to database at %s", target)
    except Exception as exc:
        logger.error("Could not connect to database at %s: %s", target, exc)
        raise
