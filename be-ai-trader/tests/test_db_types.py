from datetime import UTC, datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy import DateTime, Numeric, Uuid, literal, select, text
from sqlalchemy.exc import StatementError
from sqlalchemy.orm import Mapped, configure_mappers, registry

from app.db.base import Base, BaseEntity
from app.db.session import engine as app_engine
from app.db.types import DecimalNumeric, UTCDateTime


@pytest.fixture
def sample_table():
    """A table built from BaseEntity, kept out of the app's own metadata."""

    class SampleBase(BaseEntity):
        __abstract__ = True
        registry = registry(type_annotation_map=Base.type_annotation_map)
        metadata = registry.metadata

    class Sample(SampleBase):
        __tablename__ = "sample_base_entity"
        price: Mapped[Decimal]

    configure_mappers()
    return Sample


async def test_base_entity_sets_uuid_utc_times_and_decimals(db_session, sample_table):
    columns = sample_table.__table__.c
    assert isinstance(columns.id.type, Uuid)
    assert isinstance(columns.price.type, DecimalNumeric)
    conn = await db_session.connection()
    await conn.run_sync(sample_table.metadata.create_all)

    row = sample_table(price=Decimal("0.000000000000000001"))
    db_session.add(row)
    await db_session.flush()
    await db_session.refresh(row)

    assert row.id.version == 7
    assert row.price == Decimal("0.000000000000000001")
    assert row.created_at.utcoffset() == row.updated_at.utcoffset() == timedelta(0)


def test_column_types_in_the_database():
    numeric, time = DecimalNumeric().impl, UTCDateTime().impl
    assert isinstance(numeric, Numeric)
    assert (numeric.precision, numeric.scale) == (38, 18)
    assert isinstance(time, DateTime)
    assert time.timezone is True


@pytest.mark.parametrize("value", [Decimal("12345678901234567890.123456789012345678"), 5, None])
async def test_decimal_round_trip_is_exact(db_session, value):
    assert await db_session.scalar(select(literal(value, DecimalNumeric))) == value


@pytest.mark.parametrize("value", [1.5, True, "1.5"])
async def test_decimal_rejects_other_types(db_session, value):
    with pytest.raises(StatementError, match="Use Decimal"):
        await db_session.scalar(select(literal(value, DecimalNumeric)))


@pytest.mark.parametrize("value", ["NaN", "Infinity"])
async def test_decimal_rejects_values_that_are_not_finite(db_session, value):
    with pytest.raises(StatementError, match="finite"):
        await db_session.scalar(select(literal(Decimal(value), DecimalNumeric)))


async def test_time_is_converted_to_utc(db_session):
    india = timezone(timedelta(hours=5, minutes=30))
    saved = await db_session.scalar(
        select(literal(datetime(2026, 1, 1, 5, 30, tzinfo=india), UTCDateTime))
    )
    assert saved == datetime(2026, 1, 1, tzinfo=UTC)
    assert saved.utcoffset() == timedelta(0)


async def test_time_without_a_time_zone_is_rejected(db_session):
    with pytest.raises(StatementError, match="no time zone"):
        await db_session.scalar(select(literal(datetime(2026, 1, 1), UTCDateTime)))


async def test_app_connections_use_utc():
    try:
        async with app_engine.connect() as conn:
            assert await conn.scalar(text("SHOW timezone")) == "UTC"
    finally:
        await app_engine.dispose()  # each test has its own event loop


async def test_time_column_works_with_time_spans(db_session):
    now = literal(datetime(2026, 1, 2, tzinfo=UTC), UTCDateTime)
    assert await db_session.scalar(select(now - timedelta(days=1))) == datetime(
        2026, 1, 1, tzinfo=UTC
    )
