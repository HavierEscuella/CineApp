"""Plan, subscription and payment schemas."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.domain.enums import PaymentStatus, PlanType, Quality, SubscriptionStatus
from app.schemas.common import OrmModel


class PlanOut(BaseModel):
    type: PlanType
    title: str
    price_uah: int
    period_days: int
    allows_premium_content: bool
    max_quality: Quality
    has_ads: bool


class SubscribeIn(BaseModel):
    card_token: str = Field(
        min_length=1,
        max_length=100,
        description="Token from the payment form. In the sandbox 'tok_fail*' is declined.",
    )


class SubscriptionOut(OrmModel):
    id: int
    plan: PlanType
    status: SubscriptionStatus
    started_at: datetime
    expires_at: datetime


class MySubscriptionOut(BaseModel):
    plan: PlanOut
    subscription: SubscriptionOut | None


class PaymentOut(OrmModel):
    id: int
    plan: PlanType
    amount_uah: int
    status: PaymentStatus
    reference: str
    paid_at: datetime
