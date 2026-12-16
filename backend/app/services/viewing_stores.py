"""Repository-backed implementations of the Observer ports for playback."""

from datetime import datetime

from app.models import WatchHistory
from app.repositories.viewing_repository import HistoryRepository, ViewLogRepository


class RepositoryHistoryStore:
    """Implements domain.events.HistoryStore: creates or updates the resume point."""

    def __init__(self, history: HistoryRepository) -> None:
        self._history = history

    def save_progress(
        self,
        user_id: int,
        media_id: int,
        episode_id: int | None,
        position_sec: int,
        duration_sec: int,
        completed: bool,
        at: datetime,
    ) -> None:
        entry = self._history.find(user_id, media_id, episode_id)
        if entry is None:
            entry = WatchHistory(user_id=user_id, media_id=media_id, episode_id=episode_id)
            self._history.add(entry)
        entry.position_sec = position_sec
        entry.duration_sec = duration_sec
        entry.completed = entry.completed or completed
        entry.updated_at = at
        self._history.commit()


class RepositoryViewLogStore:
    """Implements domain.events.ViewLogStore."""

    def __init__(self, views: ViewLogRepository) -> None:
        self._views = views

    def add_watched_seconds(self, view_id: int, seconds: int) -> None:
        self._views.add_seconds(view_id, seconds)
        self._views.commit()
