"""Target interface of the Adapter pattern and the in-app channel."""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Recipient:
    user_id: int
    email: str
    display_name: str


class NotificationChannel(Protocol):
    """Adapter: Target. The one interface NotificationService knows."""

    def send(self, recipient: Recipient, message: str) -> None: ...


class NotificationStore(Protocol):
    def save(self, user_id: int, message: str) -> None: ...


class InAppChannel:
    """Not an adapter: a native NotificationChannel that stores the message in the app."""

    def __init__(self, store: NotificationStore) -> None:
        self._store = store

    def send(self, recipient: Recipient, message: str) -> None:
        self._store.save(recipient.user_id, message)
