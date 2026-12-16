"""Facade (GoF): one entry point for the whole "buy / cancel Premium" scenario.

subscribe() touches the plan factory, the payment adapter, two repositories and the
notification channels; callers (the router) see one simple method.
"""

from collections.abc import Callable
from datetime import datetime, timedelta

from app.domain.enums import ChannelType, PaymentStatus, PlanType, SubscriptionStatus
from app.domain.errors import AlreadySubscribedError, NoSubscriptionError, PaymentFailedError
from app.domain.notifications import NotificationService
from app.domain.payments import PaymentGateway, PaymentRequest
from app.models import Payment, Subscription, User
from app.repositories.subscription_repository import PaymentRepository, SubscriptionRepository
from app.schemas.subscription import MySubscriptionOut, SubscriptionOut
from app.services.notification_support import to_recipient
from app.services.plan_service import PlanService, to_plan_out

WELCOME_MESSAGE = "Дякуємо! Преміум активний до {date:%d.%m.%Y}: 4K, без реклами, ексклюзиви."
CANCEL_MESSAGE = "Підписку скасовано. Преміум діятиме до {date:%d.%m.%Y}."


class SubscriptionFacade:
    def __init__(
        self,
        plans: PlanService,
        subscriptions: SubscriptionRepository,
        payments: PaymentRepository,
        gateway: PaymentGateway,
        notifications: NotificationService,
        now: Callable[[], datetime],
    ) -> None:
        self._plans = plans
        self._subscriptions = subscriptions
        self._payments = payments
        self._gateway = gateway
        self._notifications = notifications
        self._now = now

    def my_subscription(self, user: User) -> MySubscriptionOut:
        current = self._subscriptions.current_for_user(user.id, self._now())
        return MySubscriptionOut(
            plan=to_plan_out(self._plans.current_plan(user)),
            subscription=SubscriptionOut.model_validate(current) if current else None,
        )

    def subscribe(self, user: User, card_token: str) -> Subscription:
        now = self._now()
        if self._subscriptions.current_for_user(user.id, now) is not None:
            raise AlreadySubscribedError()
        plan = self._plans.plan_for(PlanType.PREMIUM)
        request = PaymentRequest(user.id, plan.price_uah, f"CineApp {plan.title}", card_token)
        result = self._gateway.charge(request)
        payment = Payment(
            user_id=user.id,
            plan=plan.type,
            amount_uah=plan.price_uah,
            status=PaymentStatus.PAID if result.success else PaymentStatus.FAILED,
            reference=result.reference,
            paid_at=now,
        )
        self._payments.add(payment)
        if not result.success:
            self._payments.commit()
            raise PaymentFailedError(result.reason)
        subscription = Subscription(
            user_id=user.id,
            plan=plan.type,
            started_at=now,
            expires_at=now + timedelta(days=plan.period_days),
        )
        self._subscriptions.add(subscription)
        payment.subscription_id = subscription.id
        self._subscriptions.commit()
        self._announce(user, WELCOME_MESSAGE.format(date=subscription.expires_at))
        return subscription

    def cancel(self, user: User) -> Subscription:
        subscription = self._subscriptions.current_for_user(user.id, self._now())
        if subscription is None or subscription.status == SubscriptionStatus.CANCELLED:
            raise NoSubscriptionError()
        subscription.status = SubscriptionStatus.CANCELLED
        self._subscriptions.commit()
        self._announce(user, CANCEL_MESSAGE.format(date=subscription.expires_at))
        return subscription

    def _announce(self, user: User, message: str) -> None:
        recipient = to_recipient(user)
        self._notifications.notify(recipient, message, ChannelType.IN_APP)
        self._notifications.notify(recipient, message, ChannelType.EMAIL)
