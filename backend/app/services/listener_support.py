"""Infrastructure helpers for Observer listeners."""

from collections.abc import Callable
from typing import Generic, TypeVar

from app.domain.events import EventListener

EventT = TypeVar("EventT")


class TransactionalListener(Generic[EventT]):
    """Decorator around a listener: rolls back its unfinished DB work if it fails.

    The playback data is already committed by the facade, so the rollback only discards the
    failing listener's own changes and the next listeners get a clean session.
    """

    def __init__(self, listener: EventListener[EventT], rollback: Callable[[], None]) -> None:
        self.wrapped = listener
        self._rollback = rollback

    def handle(self, event: EventT) -> None:
        try:
            self.wrapped.handle(event)
        except Exception:
            self._rollback()
            raise
