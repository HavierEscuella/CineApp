"""Observer tests: all listeners are called and one failure does not break the others."""

from datetime import datetime

from app.domain.events import (
    EventPublisher,
    FinishedTitleListener,
    MediaPublishedEvent,
    NewReleaseListener,
    PlaybackEvent,
    ViewTimeListener,
    WatchHistoryListener,
)


class FakeNotifier:
    def __init__(self) -> None:
        self.sent: list[tuple[int, str]] = []

    def notify(self, user_id: int, message: str) -> None:
        self.sent.append((user_id, message))


class FakeHistory:
    def __init__(self) -> None:
        self.saved: list[tuple[int, int, int | None, int, bool]] = []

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
        self.saved.append((user_id, media_id, episode_id, position_sec, completed))


class FakeViewLog:
    def __init__(self) -> None:
        self.added: list[tuple[int, int]] = []

    def add_watched_seconds(self, view_id: int, seconds: int) -> None:
        self.added.append((view_id, seconds))


class FakeAudience:
    def interested_in_genres(self, genre_ids: frozenset[int]) -> list[int]:
        return [7, 8]


class BrokenListener:
    def handle(self, event: PlaybackEvent) -> None:
        raise RuntimeError("boom")


def playback_event(delta: int = 15, finished: bool = False) -> PlaybackEvent:
    return PlaybackEvent(
        user_id=1,
        view_id=5,
        media_id=2,
        media_title="Dune",
        episode_id=None,
        position_sec=300,
        duration_sec=600,
        watched_delta_sec=delta,
        completed=finished,
        title_finished=finished,
        occurred_at=datetime(2026, 1, 1),
    )


def test_publish_calls_every_listener() -> None:
    history, view_log, notifier = FakeHistory(), FakeViewLog(), FakeNotifier()
    publisher: EventPublisher[PlaybackEvent] = EventPublisher()
    for listener in (
        WatchHistoryListener(history),
        ViewTimeListener(view_log),
        FinishedTitleListener(notifier),
    ):
        publisher.subscribe(listener)

    errors = publisher.publish(playback_event(finished=True))

    assert errors == []
    assert history.saved == [(1, 2, None, 300, True)]
    assert view_log.added == [(5, 15)]
    assert "Dune" in notifier.sent[0][1]


def test_failing_listener_does_not_stop_the_others() -> None:
    view_log = FakeViewLog()
    publisher: EventPublisher[PlaybackEvent] = EventPublisher()
    publisher.subscribe(BrokenListener())
    publisher.subscribe(ViewTimeListener(view_log))

    errors = publisher.publish(playback_event())

    assert len(errors) == 1 and isinstance(errors[0], RuntimeError)
    assert view_log.added == [(5, 15)]


def test_subscribe_is_idempotent_and_unsubscribe_works() -> None:
    publisher: EventPublisher[PlaybackEvent] = EventPublisher()
    listener = ViewTimeListener(FakeViewLog())

    publisher.subscribe(listener)
    publisher.subscribe(listener)
    assert len(publisher.listeners) == 1

    publisher.unsubscribe(listener)
    assert publisher.listeners == []


def test_zero_delta_and_unfinished_title_do_nothing() -> None:
    view_log, notifier = FakeViewLog(), FakeNotifier()

    ViewTimeListener(view_log).handle(playback_event(delta=0))
    FinishedTitleListener(notifier).handle(playback_event())

    assert view_log.added == [] and notifier.sent == []


def test_new_release_notifies_the_whole_audience() -> None:
    notifier = FakeNotifier()
    listener = NewReleaseListener(FakeAudience(), notifier)

    listener.handle(MediaPublishedEvent(1, "Arrival", frozenset({2})))

    assert [user_id for user_id, _ in notifier.sent] == [7, 8]
