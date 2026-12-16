"""Queries for resume points and the view log."""

from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.models import Media, ViewLog, WatchHistory, media_genres
from app.repositories.base import Repository


class HistoryRepository(Repository):
    def find(self, user_id: int, media_id: int, episode_id: int | None) -> WatchHistory | None:
        query = select(WatchHistory).where(
            WatchHistory.user_id == user_id,
            WatchHistory.media_id == media_id,
            (
                WatchHistory.episode_id.is_(None)
                if episode_id is None
                else WatchHistory.episode_id == episode_id
            ),
        )
        return self._session.scalar(query)

    def latest_for_media(self, user_id: int, media_id: int) -> WatchHistory | None:
        query = (
            select(WatchHistory)
            .where(WatchHistory.user_id == user_id, WatchHistory.media_id == media_id)
            .order_by(WatchHistory.updated_at.desc(), WatchHistory.id.desc())
        )
        return self._session.scalars(query).first()

    def recent(self, user_id: int, limit: int) -> list[WatchHistory]:
        """The newest resume point of each title, newest first."""
        query = (
            select(WatchHistory)
            .where(WatchHistory.user_id == user_id)
            .options(
                selectinload(WatchHistory.media).selectinload(Media.genres),
                selectinload(WatchHistory.episode),
            )
            .order_by(WatchHistory.updated_at.desc(), WatchHistory.id.desc())
        )
        seen: set[int] = set()
        result: list[WatchHistory] = []
        for entry in self._session.scalars(query):
            if entry.media_id not in seen:
                seen.add(entry.media_id)
                result.append(entry)
        return result[:limit]

    def watched_media_ids(self, user_id: int) -> set[int]:
        query = select(WatchHistory.media_id).where(WatchHistory.user_id == user_id)
        return set(self._session.scalars(query))

    def genre_weights(self, user_id: int) -> dict[int, float]:
        """How many history rows the user has per genre (the taste profile)."""
        query = (
            select(media_genres.c.genre_id, func.count(WatchHistory.id))
            .join(media_genres, media_genres.c.media_id == WatchHistory.media_id)
            .where(WatchHistory.user_id == user_id)
            .group_by(media_genres.c.genre_id)
        )
        return {genre_id: float(count) for genre_id, count in self._session.execute(query)}

    def delete_for_media(self, user_id: int, media_id: int) -> None:
        query = select(WatchHistory).where(
            WatchHistory.user_id == user_id, WatchHistory.media_id == media_id
        )
        for entry in self._session.scalars(query):
            self._session.delete(entry)
        self._session.flush()


class ViewLogRepository(Repository):
    def get(self, view_id: int) -> ViewLog | None:
        return self._session.get(ViewLog, view_id)

    def add_seconds(self, view_id: int, seconds: int) -> None:
        view = self._session.get(ViewLog, view_id)
        if view is not None:
            view.watched_seconds += seconds
            self._session.flush()
