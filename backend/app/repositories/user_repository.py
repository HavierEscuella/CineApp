"""Queries for users and viewer profiles."""

from sqlalchemy import func, select

from app.models import Genre, User
from app.repositories.base import Repository


class UserRepository(Repository):
    def get(self, user_id: int) -> User | None:
        return self._session.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        return self._session.scalar(select(User).where(User.email == email.lower()))

    def list_page(self, limit: int, offset: int) -> list[User]:
        query = select(User).order_by(User.id).limit(limit).offset(offset)
        return list(self._session.scalars(query))

    def count(self) -> int:
        return self._session.scalar(select(func.count(User.id))) or 0

    def genres_by_ids(self, genre_ids: list[int]) -> list[Genre]:
        return list(self._session.scalars(select(Genre).where(Genre.id.in_(genre_ids))))
