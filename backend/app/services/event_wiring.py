"""Builds the Observer publishers: which listeners react to which event."""

from collections.abc import Callable

from app.domain.events import (
    AudienceFinder,
    EventListener,
    EventPublisher,
    FinishedTitleListener,
    MediaPublishedEvent,
    NewReleaseListener,
    Notifier,
    PlaybackEvent,
    ViewTimeListener,
    WatchHistoryListener,
)
from app.repositories.viewing_repository import HistoryRepository, ViewLogRepository
from app.services.listener_support import TransactionalListener
from app.services.viewing_stores import RepositoryHistoryStore, RepositoryViewLogStore


def build_playback_publisher(
    history: HistoryRepository,
    views: ViewLogRepository,
    notifier: Notifier,
    rollback: Callable[[], None],
) -> EventPublisher[PlaybackEvent]:
    """Observers of PlaybackEvent; a new reaction is one more entry in the list."""
    listeners: list[EventListener[PlaybackEvent]] = [
        WatchHistoryListener(RepositoryHistoryStore(history)),
        ViewTimeListener(RepositoryViewLogStore(views)),
        FinishedTitleListener(notifier),
    ]
    publisher: EventPublisher[PlaybackEvent] = EventPublisher()
    for listener in listeners:
        publisher.subscribe(TransactionalListener(listener, rollback))
    return publisher


def build_release_publisher(
    audience: AudienceFinder, notifier: Notifier, rollback: Callable[[], None]
) -> EventPublisher[MediaPublishedEvent]:
    """Observers of MediaPublishedEvent."""
    publisher: EventPublisher[MediaPublishedEvent] = EventPublisher()
    publisher.subscribe(TransactionalListener(NewReleaseListener(audience, notifier), rollback))
    return publisher
