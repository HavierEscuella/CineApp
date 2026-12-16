"""Reports: the ReportGenerator template method and its four concrete reports."""

from app.domain.reports.base import (
    Cell,
    Chart,
    Column,
    PaymentRecord,
    Report,
    ReportDataSource,
    ReportGenerator,
    Series,
    ViewRecord,
)
from app.domain.reports.popular_genres import PopularGenresReport
from app.domain.reports.popular_titles import PopularTitlesReport
from app.domain.reports.subscription_income import SubscriptionIncomeReport
from app.domain.reports.user_activity import UserActivityReport

__all__ = [
    "Cell",
    "Chart",
    "Column",
    "PaymentRecord",
    "PopularGenresReport",
    "PopularTitlesReport",
    "Report",
    "ReportDataSource",
    "ReportGenerator",
    "Series",
    "SubscriptionIncomeReport",
    "UserActivityReport",
    "ViewRecord",
]
