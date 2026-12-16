"""Plan: the product of a plan factory (a family of consistent policies)."""

from dataclasses import dataclass

from app.domain.enums import PlanType
from app.domain.plans.policies import AdPolicy, QualityPolicy


@dataclass(frozen=True)
class Plan:
    type: PlanType
    title: str
    price_uah: int
    period_days: int
    allows_premium_content: bool
    quality_policy: QualityPolicy
    ad_policy: AdPolicy
