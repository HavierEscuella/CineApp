"""Adapter (GoF): brings external mail and push clients to the NotificationChannel interface.

Each external client (Adaptee) has its own API; an adapter converts send(recipient,
message) into that API, so NotificationService treats all channels the same way.
"""

from html import escape
from typing import Protocol

from app.domain.notifications.channels import Recipient

EMAIL_SUBJECT = "CineApp: сповіщення"
PUSH_TITLE = "CineApp"
USER_TOPIC = "user-{user_id}"


class MailClient(Protocol):
    """Adaptee interface: an SMTP-style mail client."""

    def send_mail(self, to: str, subject: str, html: str) -> None: ...


class PushClient(Protocol):
    """Adaptee interface: a Firebase-style push messaging client."""

    def send_to_token(self, token: str, payload: dict[str, str]) -> None: ...


class EmailChannelAdapter:
    """Adapter: wraps a MailClient."""

    def __init__(self, client: MailClient) -> None:
        self._client = client

    def send(self, recipient: Recipient, message: str) -> None:
        html = f"<p>Привіт, {escape(recipient.display_name)}!</p><p>{escape(message)}</p>"
        self._client.send_mail(to=recipient.email, subject=EMAIL_SUBJECT, html=html)


class PushChannelAdapter:
    """Adapter: wraps a PushClient; every user is subscribed to a personal topic."""

    def __init__(self, client: PushClient) -> None:
        self._client = client

    def send(self, recipient: Recipient, message: str) -> None:
        token = USER_TOPIC.format(user_id=recipient.user_id)
        self._client.send_to_token(token, {"title": PUSH_TITLE, "body": message})
