import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.db.types import DecimalNumeric, UTCDateTime


class Base(DeclarativeBase):
    # `Mapped[Decimal]` and `Mapped[datetime]` columns follow the database rules by default.
    type_annotation_map = {Decimal: DecimalNumeric, datetime: UTCDateTime}


class UUIDMixin:
    """UUID v7 primary key, made by Postgres (18 or newer). Newer rows get higher ids."""

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, server_default=func.uuidv7())


class CreatedAtMixin:
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class TimestampMixin(CreatedAtMixin):
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())


class BaseEntity(UUIDMixin, TimestampMixin, Base):
    """Start most tables from this: UUID id plus UTC created_at and updated_at."""

    __abstract__ = True
