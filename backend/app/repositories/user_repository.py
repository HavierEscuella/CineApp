"""Queries for users and viewer profiles."""

from sqlalchemy import func, select

from app.models import (
    Favorite,
    Genre,
    User,
    UserProfile,
    media_genres,
    profile_genres,
)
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

    def interested_in_genres(self, genre_ids: frozenset[int]) -> list[int]:
        """Users who chose one of the genres in their profile or favorited a title of it."""
        by_profile = (
            select(UserProfile.user_id)
            .join(profile_genres, profile_genres.c.profile_id == UserProfile.id)
            .where(profile_genres.c.genre_id.in_(genre_ids))
        )
        by_favorites = (
            select(Favorite.user_id)
            .join(media_genres, media_genres.c.media_id == Favorite.media_id)
            .where(media_genres.c.genre_id.in_(genre_ids))
        )
        rows = self._session.scalars(by_profile.union(by_favorites))
        return sorted(set(rows))
