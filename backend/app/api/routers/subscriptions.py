"""Plans, my subscription and payments."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import AdminUser, CurrentUser, Services
from app.schemas.common import ErrorResponse, Page, PageParams
from app.schemas.subscription import (
    MySubscriptionOut,
    PaymentOut,
    PlanOut,
    SubscribeIn,
    SubscriptionOut,
)
from app.services.plan_service import to_plan_out

router = APIRouter(tags=["subscriptions"])


@router.get("/plans", summary="Available plans: quality, ads and price")
def list_plans(services: Services) -> list[PlanOut]:
    return [to_plan_out(plan) for plan in services.plans.catalog()]


@router.get("/me/subscription", summary="My current plan and subscription")
def my_subscription(user: CurrentUser, services: Services) -> MySubscriptionOut:
    return services.subscription_facade.my_subscription(user)


@router.post(
    "/me/subscription",
    status_code=status.HTTP_201_CREATED,
    summary="Buy Premium (payment goes through the PaymentGateway adapter)",
    responses={
        400: {"model": ErrorResponse, "description": "Payment declined"},
        409: {"model": ErrorResponse, "description": "Premium is already active"},
    },
)
def subscribe(data: SubscribeIn, user: CurrentUser, services: Services) -> SubscriptionOut:
    subscription = services.subscription_facade.subscribe(user, data.card_token)
    return SubscriptionOut.model_validate(subscription)


@router.delete(
    "/me/subscription",
    summary="Cancel renewal; Premium stays active until the end of the paid period",
    responses={400: {"model": ErrorResponse, "description": "No active subscription"}},
)
def cancel_subscription(user: CurrentUser, services: Services) -> SubscriptionOut:
    return SubscriptionOut.model_validate(services.subscription_facade.cancel(user))


@router.get("/me/payments", summary="My payment history")
def my_payments(user: CurrentUser, services: Services) -> list[PaymentOut]:
    return [
        PaymentOut.model_validate(item) for item in services.payment_repo.list_for_user(user.id)
    ]


@router.get("/admin/subscriptions", tags=["admin"], summary="All subscriptions (paginated)")
def list_subscriptions(
    _admin: AdminUser, services: Services, page: Annotated[PageParams, Depends()]
) -> list[SubscriptionOut]:
    items = services.subscription_repo.list_all(page.limit, page.offset)
    return [SubscriptionOut.model_validate(item) for item in items]


@router.post(
    "/admin/subscriptions/process",
    tags=["admin"],
    summary="Run the expiry job now: warn about ending Premium and close lapsed ones",
)
def process_subscriptions(_admin: AdminUser, services: Services) -> dict[str, int]:
    warned, closed = services.subscription_jobs.run()
    return {"warned": warned, "expired": closed}
