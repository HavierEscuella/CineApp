"""A closed date range used by statistics, leaderboards and reports."""

from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from app.domain.errors import ValidationError

DEFAULT_PERIOD_DAYS = 30
MAX_PERIOD_DAYS = 366


@dataclass(frozen=True)
class DatePeriod:
    start: date
    end: date

    def __post_init__(self) -> None:
        if self.start > self.end:
            raise ValidationError("'from' must not be later than 'to'")
        if (self.end - self.start).days > MAX_PERIOD_DAYS:
            raise ValidationError("Period must not be longer than 1 year")

    @classmethod
    def last_days(cls, days: int, today: date) -> "DatePeriod":
        return cls(today - timedelta(days=days - 1), today)

    @property
    def start_datetime(self) -> datetime:
        return datetime.combine(self.start, time.min)

    @property
    def end_datetime(self) -> datetime:
        """Exclusive upper bound: the first moment after the period."""
        return datetime.combine(self.end + timedelta(days=1), time.min)

    def contains(self, day: date) -> bool:
        return self.start <= day <= self.end

    def weeks(self) -> Iterator[date]:
        """Mondays of every week that overlaps the period."""
        monday = self.start - timedelta(days=self.start.weekday())
        while monday <= self.end:
            yield monday
            monday += timedelta(days=7)
