"""Ports (Protocols) through which listeners reach data and notifications (DIP)."""

from datetime import datetime
from typing import Protocol


class Notifier(Protocol):
    def notify(self, user_id: int, message: str) -> None: ...


class HistoryStore(Protocol):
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
        """Creates or updates the resume point of this user for this film or episode."""
        ...


class ViewLogStore(Protocol):
    def add_watched_seconds(self, view_id: int, seconds: int) -> None: ...


class AudienceFinder(Protocol):
    def interested_in_genres(self, genre_ids: frozenset[int]) -> list[int]:
        """Ids of users who like at least one of the genres (profile choice or favorites)."""
        ...
