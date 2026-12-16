"""Subscription plans: Abstract Factory that creates quality and ad policies."""

from app.domain.plans.factories import (
    FreePlanFactory,
    PlanFactory,
    PlanFactoryProvider,
    PremiumPlanFactory,
)
from app.domain.plans.plan import Plan
from app.domain.plans.policies import (
    AdBreak,
    AdPolicy,
    CappedQualityPolicy,
    NoAdPolicy,
    PeriodicAdPolicy,
    QualityPolicy,
    qualities_up_to,
)

__all__ = [
    "AdBreak",
    "AdPolicy",
    "CappedQualityPolicy",
    "FreePlanFactory",
    "NoAdPolicy",
    "PeriodicAdPolicy",
    "Plan",
    "PlanFactory",
    "PlanFactoryProvider",
    "PremiumPlanFactory",
    "QualityPolicy",
    "qualities_up_to",
]
