"""Events published after something happens in the domain."""

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class PlaybackEvent:
    """Published by PlaybackFacade every time the player reports its position."""

    user_id: int
    view_id: int
    media_id: int
    media_title: str
    episode_id: int | None
    position_sec: int
    duration_sec: int
    watched_delta_sec: int
    completed: bool
    title_finished: bool  # a film ended or the last episode of a series ended
    occurred_at: datetime


@dataclass(frozen=True)
class MediaPublishedEvent:
    """Published by the admin catalog service when a new film or series appears."""

    media_id: int
    title: str
    genre_ids: frozenset[int]
