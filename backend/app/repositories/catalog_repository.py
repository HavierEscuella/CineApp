"""Queries for genres, films and series."""

from typing import Any

from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import selectinload

from app.domain.catalog import CatalogQuery
from app.domain.enums import SortBy
from app.models import Episode, Genre, Media, Season, media_genres
from app.repositories.base import Repository

TREE_LOADERS = (
    selectinload(Media.genres),
    selectinload(Media.seasons).selectinload(Season.episodes),
)


class GenreRepository(Repository):
    def list_all(self) -> list[Genre]:
        return list(self._session.scalars(select(Genre).order_by(Genre.name)))

    def get(self, genre_id: int) -> Genre | None:
        return self._session.get(Genre, genre_id)

    def get_by_name(self, name: str) -> Genre | None:
        return self._session.scalar(select(Genre).where(Genre.name == name))

    def by_ids(self, genre_ids: list[int]) -> list[Genre]:
        return list(self._session.scalars(select(Genre).where(Genre.id.in_(genre_ids))))


class MediaRepository(Repository):
    def get(self, media_id: int) -> Media | None:
        query = select(Media).where(Media.id == media_id).options(*TREE_LOADERS)
        return self._session.scalar(query)

    def search(self, query: CatalogQuery, limit: int, offset: int) -> tuple[list[Media], int]:
        filtered = self._apply_filters(select(Media), query)
        total = self._session.scalar(select(func.count()).select_from(filtered.subquery())) or 0
        page = self._apply_sort(filtered, query.sort).limit(limit).offset(offset)
        return list(self._session.scalars(page.options(*TREE_LOADERS))), total

    def list_all(self) -> list[Media]:
        return list(self._session.scalars(select(Media).options(selectinload(Media.genres))))

    def by_ids(self, media_ids: list[int]) -> list[Media]:
        query = select(Media).where(Media.id.in_(media_ids)).options(*TREE_LOADERS)
        return list(self._session.scalars(query))

    def countries(self) -> list[str]:
        return list(self._session.scalars(select(Media.country).distinct().order_by(Media.country)))

    def year_bounds(self) -> tuple[int, int] | None:
        row = self._session.execute(select(func.min(Media.year), func.max(Media.year))).one()
        return None if row[0] is None else (row[0], row[1])

    def increment_views(self, media_id: int) -> None:
        media = self._session.get(Media, media_id)
        if media is not None:
            media.view_count += 1
            self._session.flush()

    def get_season(self, season_id: int) -> Season | None:
        return self._session.get(Season, season_id)

    def get_episode(self, episode_id: int) -> Episode | None:
        return self._session.get(Episode, episode_id)

    @staticmethod
    def _apply_filters(
        statement: Select[tuple[Media]], query: CatalogQuery
    ) -> Select[tuple[Media]]:
        if query.text:
            pattern = f"%{query.text}%"
            statement = statement.where(
                or_(Media.title.ilike(pattern), Media.description.ilike(pattern))
            )
        if query.kind is not None:
            statement = statement.where(Media.kind == query.kind)
        if query.country is not None:
            statement = statement.where(Media.country == query.country)
        if query.year_from is not None:
            statement = statement.where(Media.year >= query.year_from)
        if query.year_to is not None:
            statement = statement.where(Media.year <= query.year_to)
        if query.min_rating is not None:
            statement = statement.where(Media.rating >= query.min_rating)
        if query.premium_only is not None:
            statement = statement.where(Media.is_premium.is_(query.premium_only))
        if query.genre_id is not None:
            in_genre = select(media_genres.c.media_id).where(
                media_genres.c.genre_id == query.genre_id
            )
            statement = statement.where(Media.id.in_(in_genre))
        return statement

    @staticmethod
    def _apply_sort(statement: Select[tuple[Media]], sort: SortBy) -> Select[tuple[Media]]:
        orders: dict[SortBy, tuple[Any, ...]] = {
            SortBy.NEWEST: (Media.year.desc(), Media.id.desc()),
            SortBy.RATING: (Media.rating.desc(), Media.id.desc()),
            SortBy.POPULAR: (Media.view_count.desc(), Media.id.desc()),
            SortBy.TITLE: (Media.title, Media.id),
        }
        return statement.order_by(*orders[sort])
