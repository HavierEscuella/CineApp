"""Queries for favourites and ratings."""

from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.models import Favorite, Media, Rating, media_genres
from app.repositories.base import Repository


class FavoriteRepository(Repository):
    def get(self, user_id: int, media_id: int) -> Favorite | None:
        query = select(Favorite).where(Favorite.user_id == user_id, Favorite.media_id == media_id)
        return self._session.scalar(query)

    def list_media(self, user_id: int) -> list[Media]:
        query = (
            select(Media)
            .join(Favorite, Favorite.media_id == Media.id)
            .where(Favorite.user_id == user_id)
            .options(selectinload(Media.genres))
            .order_by(Favorite.added_at.desc(), Favorite.id.desc())
        )
        return list(self._session.scalars(query))

    def genre_ids(self, user_id: int) -> set[int]:
        query = (
            select(media_genres.c.genre_id)
            .join(Favorite, Favorite.media_id == media_genres.c.media_id)
            .where(Favorite.user_id == user_id)
        )
        return set(self._session.scalars(query))


class RatingRepository(Repository):
    def get(self, user_id: int, media_id: int) -> Rating | None:
        query = select(Rating).where(Rating.user_id == user_id, Rating.media_id == media_id)
        return self._session.scalar(query)

    def stats(self, media_id: int) -> tuple[float | None, int]:
        """Average of the users' scores and the number of votes."""
        query = select(func.avg(Rating.score), func.count(Rating.id)).where(
            Rating.media_id == media_id
        )
        average, votes = self._session.execute(query).one()
        return (round(float(average), 1) if average is not None else None), votes
