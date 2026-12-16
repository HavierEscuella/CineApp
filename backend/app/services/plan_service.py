"""Resolves which plan a viewer has right now."""

from collections.abc import Callable
from datetime import datetime

from app.domain.enums import PlanType
from app.domain.plans import Plan, PlanFactoryProvider
from app.models import User
from app.repositories.subscription_repository import SubscriptionRepository
from app.schemas.subscription import PlanOut


def to_plan_out(plan: Plan) -> PlanOut:
    return PlanOut(
        type=plan.type,
        title=plan.title,
        price_uah=plan.price_uah,
        period_days=plan.period_days,
        allows_premium_content=plan.allows_premium_content,
        max_quality=plan.quality_policy.max_quality,
        has_ads=bool(plan.ad_policy.ad_breaks(1)),
    )


class PlanService:
    """Uses the Abstract Factory provider to turn a plan type into a ready Plan."""

    def __init__(
        self,
        provider: PlanFactoryProvider,
        subscriptions: SubscriptionRepository,
        now: Callable[[], datetime],
    ) -> None:
        self._provider = provider
        self._subscriptions = subscriptions
        self._now = now

    def plan_for(self, plan_type: PlanType) -> Plan:
        return self._provider.for_type(plan_type).create_plan()

    def current_plan(self, user: User | None) -> Plan:
        """Guests and users without a live subscription get the free plan."""
        if user is not None:
            subscription = self._subscriptions.current_for_user(user.id, self._now())
            if subscription is not None:
                return self.plan_for(subscription.plan)
        return self.plan_for(PlanType.FREE)

    def catalog(self) -> list[Plan]:
        return self._provider.all_plans()
