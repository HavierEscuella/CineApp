"""Reports R1-R4, all produced by ReportGenerator subclasses (Template Method)."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends

from app.api.deps import AdminUser, Services
from app.api.period import get_period
from app.domain.period import DatePeriod
from app.schemas.common import ErrorResponse
from app.schemas.report import ReportOut

router = APIRouter(prefix="/reports", tags=["reports"])

Period = Annotated[DatePeriod, Depends(get_period)]
BAD_PERIOD: dict[int | str, dict[str, Any]] = {
    422: {"model": ErrorResponse, "description": "from > to or longer than 1 year"}
}


@router.get("/popular-titles", summary="R1: top 10 films and series by views", responses=BAD_PERIOD)
def popular_titles(_admin: AdminUser, services: Services, period: Period) -> ReportOut:
    return services.reports.popular_titles(period)


@router.get("/popular-genres", summary="R2: genres by views", responses=BAD_PERIOD)
def popular_genres(_admin: AdminUser, services: Services, period: Period) -> ReportOut:
    return services.reports.popular_genres(period)


@router.get(
    "/user-activity", summary="R3: active users, views and hours per week", responses=BAD_PERIOD
)
def user_activity(_admin: AdminUser, services: Services, period: Period) -> ReportOut:
    return services.reports.user_activity(period)


@router.get(
    "/subscription-income", summary="R4: income from subscriptions per month", responses=BAD_PERIOD
)
def subscription_income(_admin: AdminUser, services: Services, period: Period) -> ReportOut:
    return services.reports.subscription_income(period)
