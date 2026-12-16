"""Observer (GoF): one event, many independent reactions.

The publisher (Subject) knows listeners only through a narrow Protocol (Interface
Segregation), so adding a reaction never changes the code that publishes the event.
"""

import logging
from typing import Generic, Protocol, TypeVar

logger = logging.getLogger(__name__)

EventT = TypeVar("EventT")
EventContraT = TypeVar("EventContraT", contravariant=True)


class EventListener(Protocol[EventContraT]):
    """Observer: interface."""

    def handle(self, event: EventContraT) -> None: ...


class EventPublisher(Generic[EventT]):
    """Observer: Subject. A failing listener is logged and does not stop the others."""

    def __init__(self) -> None:
        self._listeners: list[EventListener[EventT]] = []

    @property
    def listeners(self) -> list[EventListener[EventT]]:
        return list(self._listeners)

    def subscribe(self, listener: EventListener[EventT]) -> None:
        if listener not in self._listeners:
            self._listeners.append(listener)

    def unsubscribe(self, listener: EventListener[EventT]) -> None:
        self._listeners.remove(listener)

    def publish(self, event: EventT) -> list[Exception]:
        """Notifies every listener; returns the errors that were caught and logged."""
        errors: list[Exception] = []
        for listener in self._listeners:
            try:
                listener.handle(event)
            except Exception as error:  # isolation of listeners is the point of this class
                logger.exception("Listener %s failed", type(listener).__name__)
                errors.append(error)
        return errors
