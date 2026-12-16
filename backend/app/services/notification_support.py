"""Wiring of NotificationService: adapters, the in-app store and the listeners' Notifier."""

from app.core.clients import PushMessagingClient, SmtpMailClient
from app.core.config import Settings
from app.domain.enums import ChannelType
from app.domain.notifications import (
    EmailChannelAdapter,
    InAppChannel,
    NotificationService,
    PushChannelAdapter,
    Recipient,
)
from app.models import Notification, User
from app.repositories.notification_repository import NotificationRepository
from app.repositories.user_repository import UserRepository


def to_recipient(user: User) -> Recipient:
    return Recipient(user_id=user.id, email=user.email, display_name=user.display_name)


class RepositoryNotificationStore:
    """Implements domain.notifications.NotificationStore for the in-app channel."""

    def __init__(self, notifications: NotificationRepository) -> None:
        self._notifications = notifications

    def save(self, user_id: int, message: str) -> None:
        self._notifications.add(Notification(user_id=user_id, message=message))
        self._notifications.commit()


def build_notification_service(
    settings: Settings, notifications: NotificationRepository
) -> NotificationService:
    """Registers one channel per ChannelType; adapters hide the external clients."""
    dry_run = settings.notifications_dry_run
    mail = SmtpMailClient(settings.smtp_host, settings.smtp_port, settings.smtp_sender, dry_run)
    service = NotificationService()
    service.register(ChannelType.EMAIL, EmailChannelAdapter(mail))
    service.register(ChannelType.PUSH, PushChannelAdapter(PushMessagingClient(dry_run)))
    service.register(ChannelType.IN_APP, InAppChannel(RepositoryNotificationStore(notifications)))
    return service


class UserNotifier:
    """Implements the listeners' Notifier port: event messages go to the in-app channel."""

    def __init__(self, users: UserRepository, service: NotificationService) -> None:
        self._users = users
        self._service = service

    def notify(self, user_id: int, message: str) -> None:
        user = self._users.get(user_id)
        if user is not None:
            self._service.notify(to_recipient(user), message, ChannelType.IN_APP)
