"""R3: user activity per week: active users, views and watching time."""

from datetime import date, timedelta

from app.domain.period import DatePeriod
from app.domain.reports.base import (
    SECONDS_IN_HOUR,
    Cell,
    Chart,
    Column,
    ReportGenerator,
    Series,
    ViewRecord,
)

DECIMALS = 1
DAYS_IN_WEEK = 7


class UserActivityReport(ReportGenerator):
    """Template Method: ConcreteClass."""

    title = "Активність користувачів"
    columns = [
        Column("week", "Тиждень з"),
        Column("active_users", "Активних користувачів"),
        Column("views", "Переглядів"),
        Column("hours_per_user", "Годин на користувача"),
    ]

    def collect_data(self, period: DatePeriod) -> list[ViewRecord]:
        return self._source.views(period)

    def aggregate(self, data: list[ViewRecord], period: DatePeriod) -> list[dict[str, Cell]]:
        return [self._week_row(monday, data) for monday in period.weeks()]

    def chart_spec(self) -> Chart:
        return Chart(
            x_key="week",
            series=[
                Series("views", "Переглядів", "bar"),
                Series("active_users", "Активних користувачів", "line"),
            ],
        )

    @staticmethod
    def _week_row(start: date, data: list[ViewRecord]) -> dict[str, Cell]:
        end = start + timedelta(days=DAYS_IN_WEEK)
        week = [view for view in data if start <= view.started_at.date() < end]
        users = {view.user_id for view in week}
        hours = sum(view.watched_seconds for view in week) / SECONDS_IN_HOUR
        return {
            "week": start.isoformat(),
            "active_users": len(users),
            "views": len(week),
            "hours_per_user": round(hours / len(users), DECIMALS) if users else 0.0,
        }
