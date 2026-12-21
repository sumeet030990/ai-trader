from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models.user import User
from app.repositories.base_repository import BaseRepository


class UserRepository(BaseRepository[User]):
    model = User

    async def get_by_email(self, email: str) -> User | None:
        """`email` must already be in lower case."""
        return await self.session.scalar(select(User).where(User.email == email))

    async def create_if_email_free(self, email: str, password_hash: str) -> User | None:
        """Add a user, or return None if the email is taken (also when two requests race)."""
        try:
            async with self.session.begin_nested():
                return await self.create({"email": email, "password_hash": password_hash})
        except IntegrityError:
            return None
