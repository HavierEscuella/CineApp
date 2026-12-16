"""Query parameters ?from=&to= shared by statistics and reports."""

from datetime import date, timedelta
from typing import Annotated

from fastapi import Query

from app.core.time import utc_now
from app.domain.period import DEFAULT_PERIOD_DAYS, DatePeriod


def get_period(
    start: Annotated[date | None, Query(alias="from", description="Default: 30 days ago")] = None,
    end: Annotated[date | None, Query(alias="to", description="Default: today")] = None,
) -> DatePeriod:
    """Builds the period; DatePeriod raises a 422 error if from > to or it exceeds 1 year."""
    last_day = end or utc_now().date()
    first_day = start or last_day - timedelta(days=DEFAULT_PERIOD_DAYS - 1)
    return DatePeriod(first_day, last_day)
