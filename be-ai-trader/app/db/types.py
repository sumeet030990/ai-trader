"""Column types that enforce the shared database rules: exact decimals and UTC times."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from typing import Any

from sqlalchemy import DateTime, Dialect, Interval, Numeric
from sqlalchemy.types import TypeDecorator, TypeEngine


class DecimalNumeric(TypeDecorator[Decimal]):
    """NUMERIC(38, 18) for money, prices and quantities. Floats are rejected.

    Postgres rounds values with more than 18 decimal places.
    """

    impl = Numeric(38, 18)
    cache_ok = True

    def process_bind_param(self, value: Decimal | int | None, dialect: Dialect) -> Decimal | None:
        if value is None:
            return None
        # bool is a kind of int in Python, so it needs its own check.
        if isinstance(value, bool) or not isinstance(value, Decimal | int):
            raise TypeError(f"Use Decimal for money and quantities, not {type(value).__name__}")
        value = Decimal(value)
        if not value.is_finite():
            raise ValueError("Money and quantities must be finite numbers")
        return value


class UTCDateTime(TypeDecorator[datetime]):
    """Time stored in UTC. Times without a time zone are rejected, because they are ambiguous."""

    impl = DateTime(timezone=True)
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        if value is None:
            return None
        if value.utcoffset() is None:
            raise ValueError("Time has no time zone; use datetime.now(UTC)")
        return value.astimezone(UTC)

    def process_result_value(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        return None if value is None else value.astimezone(UTC)

    def coerce_compared_value(self, op: Any, value: Any) -> TypeEngine[Any]:
        # Lets queries add or subtract a time span, e.g. `created_at - timedelta(days=1)`.
        return Interval() if isinstance(value, timedelta) else self
