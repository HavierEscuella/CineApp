"""Queries for in-app notifications."""

from sqlalchemy import func, select, update

from app.models import Notification
from app.repositories.base import Repository


class NotificationRepository(Repository):
    def list_for_user(self, user_id: int, limit: int, offset: int) -> list[Notification]:
        query = (
            select(Notification)
            .where(Notification.user_id == user_id)
            .order_by(Notification.created_at.desc(), Notification.id.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(self._session.scalars(query))

    def count_for_user(self, user_id: int) -> int:
        query = select(func.count(Notification.id)).where(Notification.user_id == user_id)
        return self._session.scalar(query) or 0

    def unread_count(self, user_id: int) -> int:
        query = select(func.count(Notification.id)).where(
            Notification.user_id == user_id, Notification.is_read.is_(False)
        )
        return self._session.scalar(query) or 0

    def mark_all_read(self, user_id: int) -> int:
        statement = (
            update(Notification)
            .where(Notification.user_id == user_id, Notification.is_read.is_(False))
            .values(is_read=True)
        )
        return self._session.execute(statement).rowcount

    def get_for_user(self, notification_id: int, user_id: int) -> Notification | None:
        query = select(Notification).where(
            Notification.id == notification_id, Notification.user_id == user_id
        )
        return self._session.scalar(query)
