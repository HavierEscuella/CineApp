"""Observer: concrete listeners of playback and catalog events."""

from app.domain.events.events import MediaPublishedEvent, PlaybackEvent
from app.domain.events.ports import AudienceFinder, HistoryStore, Notifier, ViewLogStore

FINISHED_MESSAGE = "Ви переглянули «{title}». Поставте оцінку — це покращить рекомендації."
NEW_RELEASE_MESSAGE = "У каталозі новинка за вашими вподобаннями: «{title}»."


class WatchHistoryListener:
    """Observer: remembers where the user stopped, for "continue watching"."""

    def __init__(self, store: HistoryStore) -> None:
        self._store = store

    def handle(self, event: PlaybackEvent) -> None:
        self._store.save_progress(
            event.user_id,
            event.media_id,
            event.episode_id,
            event.position_sec,
            event.duration_sec,
            event.completed,
            event.occurred_at,
        )


class ViewTimeListener:
    """Observer: adds the newly watched seconds to the view log used by reports."""

    def __init__(self, store: ViewLogStore) -> None:
        self._store = store

    def handle(self, event: PlaybackEvent) -> None:
        if event.watched_delta_sec > 0:
            self._store.add_watched_seconds(event.view_id, event.watched_delta_sec)


class FinishedTitleListener:
    """Observer: asks for a rating when a whole film or series has been watched."""

    def __init__(self, notifier: Notifier) -> None:
        self._notifier = notifier

    def handle(self, event: PlaybackEvent) -> None:
        if event.title_finished:
            self._notifier.notify(event.user_id, FINISHED_MESSAGE.format(title=event.media_title))


class NewReleaseListener:
    """Observer: tells viewers about a new title in their favourite genres."""

    def __init__(self, audience: AudienceFinder, notifier: Notifier) -> None:
        self._audience = audience
        self._notifier = notifier

    def handle(self, event: MediaPublishedEvent) -> None:
        message = NEW_RELEASE_MESSAGE.format(title=event.title)
        for user_id in self._audience.interested_in_genres(event.genre_ids):
            self._notifier.notify(user_id, message)
