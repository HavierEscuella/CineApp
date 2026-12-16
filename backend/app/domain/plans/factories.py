"""Abstract Factory (GoF): a plan factory creates a matching family of quality, ad and access rules.

A FREE plan can never be combined with the Premium ad policy by mistake, because both
products of one family always come from the same factory (Liskov: factories are interchangeable).
"""

from abc import ABC, abstractmethod

from app.domain.enums import PlanType, Quality
from app.domain.plans.plan import Plan
from app.domain.plans.policies import (
    AdPolicy,
    CappedQualityPolicy,
    NoAdPolicy,
    PeriodicAdPolicy,
    QualityPolicy,
)

PREMIUM_PRICE_UAH = 199
PREMIUM_PERIOD_DAYS = 30
FREE_AD_INTERVAL_MIN = 10
FREE_AD_LENGTH_SEC = 15


class PlanFactory(ABC):
    """Abstract Factory: AbstractFactory."""

    plan_type: PlanType
    title: str
    price_uah: int
    period_days: int
    allows_premium_content: bool

    @abstractmethod
    def create_quality_policy(self) -> QualityPolicy: ...

    @abstractmethod
    def create_ad_policy(self) -> AdPolicy: ...

    def create_plan(self) -> Plan:
        """Assembles the product family; subclasses only decide which policies to create."""
        return Plan(
            type=self.plan_type,
            title=self.title,
            price_uah=self.price_uah,
            period_days=self.period_days,
            allows_premium_content=self.allows_premium_content,
            quality_policy=self.create_quality_policy(),
            ad_policy=self.create_ad_policy(),
        )


class FreePlanFactory(PlanFactory):
    """Abstract Factory: ConcreteFactory 1 — free access with ads and up to 720p."""

    plan_type = PlanType.FREE
    title = "Безкоштовний"
    price_uah = 0
    period_days = 0
    allows_premium_content = False

    def create_quality_policy(self) -> QualityPolicy:
        return CappedQualityPolicy(Quality.P720)

    def create_ad_policy(self) -> AdPolicy:
        return PeriodicAdPolicy(FREE_AD_INTERVAL_MIN, FREE_AD_LENGTH_SEC)


class PremiumPlanFactory(PlanFactory):
    """Abstract Factory: ConcreteFactory 2 — up to 4K, no ads, exclusive titles."""

    plan_type = PlanType.PREMIUM
    title = "Преміум"
    price_uah = PREMIUM_PRICE_UAH
    period_days = PREMIUM_PERIOD_DAYS
    allows_premium_content = True

    def create_quality_policy(self) -> QualityPolicy:
        return CappedQualityPolicy(Quality.P2160)

    def create_ad_policy(self) -> AdPolicy:
        return NoAdPolicy()


class PlanFactoryProvider:
    """Picks the factory for a plan type; a new plan is one more entry (Open/Closed)."""

    def __init__(self) -> None:
        self._factories: dict[PlanType, PlanFactory] = {
            PlanType.FREE: FreePlanFactory(),
            PlanType.PREMIUM: PremiumPlanFactory(),
        }

    def for_type(self, plan_type: PlanType) -> PlanFactory:
        return self._factories[plan_type]

    def all_plans(self) -> list[Plan]:
        return [factory.create_plan() for factory in self._factories.values()]
