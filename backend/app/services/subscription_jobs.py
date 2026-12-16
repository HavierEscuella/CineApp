"""Scheduled work on subscriptions: warn before expiry and close lapsed ones."""

import logging
from collections.abc import Callable
from datetime import datetime, timedelta

from app.domain.enums import ChannelType, SubscriptionStatus
from app.domain.notifications import NotificationService
from app.repositories.subscription_repository import SubscriptionRepository
from app.repositories.user_repository import UserRepository
from app.services.notification_support import to_recipient

logger = logging.getLogger(__name__)

WARNING_MESSAGE = (
    "Преміум спливає {date:%d.%m.%Y}. Підпишіться знову, щоб не втратити 4K і ексклюзиви."
)
EXPIRED_MESSAGE = "Преміум завершився. Ви переходите на безкоштовний тариф."


class SubscriptionJobs:
    def __init__(
        self,
        subscriptions: SubscriptionRepository,
        users: UserRepository,
        notifications: NotificationService,
        now: Callable[[], datetime],
        warning_days: int,
    ) -> None:
        self._subscriptions = subscriptions
        self._users = users
        self._notifications = notifications
        self._now = now
        self._warning_days = warning_days

    def run(self) -> tuple[int, int]:
        """Returns (warnings sent, subscriptions closed)."""
        warned = self._warn_expiring()
        closed = self._close_lapsed()
        self._subscriptions.commit()
        logger.info("Subscriptions: %d warnings, %d expired", warned, closed)
        return warned, closed

    def _warn_expiring(self) -> int:
        now = self._now()
        deadline = now + timedelta(days=self._warning_days)
        count = 0
        for subscription in self._subscriptions.expiring_soon(now, deadline):
            self._send(subscription.user_id, WARNING_MESSAGE.format(date=subscription.expires_at))
            subscription.expiry_notified = True
            count += 1
        return count

    def _close_lapsed(self) -> int:
        lapsed = self._subscriptions.lapsed(self._now())
        for subscription in lapsed:
            subscription.status = SubscriptionStatus.EXPIRED
            self._send(subscription.user_id, EXPIRED_MESSAGE)
        return len(lapsed)

    def _send(self, user_id: int, message: str) -> None:
        user = self._users.get(user_id)
        if user is None:
            return
        recipient = to_recipient(user)
        self._notifications.notify(recipient, message, ChannelType.IN_APP)
        self._notifications.notify(recipient, message, ChannelType.EMAIL)
