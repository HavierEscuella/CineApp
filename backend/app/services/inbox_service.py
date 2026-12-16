"""The user's in-app notifications."""

from app.domain.errors import NotFoundError
from app.models import Notification, User
from app.repositories.notification_repository import NotificationRepository
from app.schemas.notification import NotificationOut, NotificationPage


class InboxService:
    def __init__(self, notifications: NotificationRepository) -> None:
        self._notifications = notifications

    def page(self, user: User, limit: int, offset: int) -> NotificationPage:
        items = self._notifications.list_for_user(user.id, limit, offset)
        return NotificationPage(
            items=[NotificationOut.model_validate(item) for item in items],
            total=self._notifications.count_for_user(user.id),
            unread=self._notifications.unread_count(user.id),
        )

    def mark_read(self, user: User, notification_id: int) -> Notification:
        notification = self._notifications.get_for_user(notification_id, user.id)
        if notification is None:
            raise NotFoundError("Notification", notification_id)
        notification.is_read = True
        self._notifications.commit()
        return notification

    def mark_all_read(self, user: User) -> int:
        count = self._notifications.mark_all_read(user.id)
        self._notifications.commit()
        return count
