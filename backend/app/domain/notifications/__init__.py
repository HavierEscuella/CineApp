"""Notifications: Adapter pattern over external mail/push clients plus the in-app channel."""

from app.domain.notifications.adapters import (
    EmailChannelAdapter,
    MailClient,
    PushChannelAdapter,
    PushClient,
)
from app.domain.notifications.channels import (
    InAppChannel,
    NotificationChannel,
    NotificationStore,
    Recipient,
)
from app.domain.notifications.service import NotificationService

__all__ = [
    "EmailChannelAdapter",
    "InAppChannel",
    "MailClient",
    "NotificationChannel",
    "NotificationService",
    "NotificationStore",
    "PushChannelAdapter",
    "PushClient",
    "Recipient",
]
