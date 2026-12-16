"""Queries for subscriptions and payments."""

from datetime import datetime

from sqlalchemy import select

from app.domain.enums import PaymentStatus, SubscriptionStatus
from app.models import Payment, Subscription
from app.repositories.base import Repository

LIVE_STATUSES = (SubscriptionStatus.ACTIVE, SubscriptionStatus.CANCELLED)


class SubscriptionRepository(Repository):
    def current_for_user(self, user_id: int, now: datetime) -> Subscription | None:
        """The subscription that still gives access: not expired, even if already cancelled."""
        query = (
            select(Subscription)
            .where(
                Subscription.user_id == user_id,
                Subscription.status.in_(LIVE_STATUSES),
                Subscription.expires_at > now,
            )
            .order_by(Subscription.expires_at.desc())
        )
        return self._session.scalars(query).first()

    def list_all(self, limit: int, offset: int) -> list[Subscription]:
        query = select(Subscription).order_by(Subscription.id.desc()).limit(limit).offset(offset)
        return list(self._session.scalars(query))

    def lapsed(self, now: datetime) -> list[Subscription]:
        query = select(Subscription).where(
            Subscription.status.in_(LIVE_STATUSES), Subscription.expires_at <= now
        )
        return list(self._session.scalars(query))

    def expiring_soon(self, now: datetime, deadline: datetime) -> list[Subscription]:
        query = select(Subscription).where(
            Subscription.status == SubscriptionStatus.ACTIVE,
            Subscription.expires_at > now,
            Subscription.expires_at <= deadline,
            Subscription.expiry_notified.is_(False),
        )
        return list(self._session.scalars(query))


class PaymentRepository(Repository):
    def list_for_user(self, user_id: int) -> list[Payment]:
        query = select(Payment).where(Payment.user_id == user_id).order_by(Payment.id.desc())
        return list(self._session.scalars(query))

    def paid_between(self, start: datetime, end: datetime) -> list[Payment]:
        query = (
            select(Payment)
            .where(
                Payment.status == PaymentStatus.PAID,
                Payment.paid_at >= start,
                Payment.paid_at < end,
            )
            .order_by(Payment.paid_at)
        )
        return list(self._session.scalars(query))
