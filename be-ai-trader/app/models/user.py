from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import BaseEntity


class User(BaseEntity):
    """A trader who can log in. The app has one user today (the owner)."""

    __tablename__ = "users"

    # Saved in lower case, so the same address in another case can't register twice.
    email: Mapped[str] = mapped_column(String(320), unique=True)
    # argon2 hash. The password itself is never stored.
    password_hash: Mapped[str] = mapped_column(String(255))
