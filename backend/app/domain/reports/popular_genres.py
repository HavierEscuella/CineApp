"""R2: the most popular genres by number of views."""

from collections import Counter

from app.domain.period import DatePeriod
from app.domain.reports.base import Cell, Chart, Column, ReportGenerator, Series, ViewRecord

PERCENT = 100
DECIMALS = 1


class PopularGenresReport(ReportGenerator):
    """Template Method: ConcreteClass."""

    title = "Найпопулярніші жанри"
    columns = [
        Column("genre", "Жанр"),
        Column("views", "Переглядів"),
        Column("share", "Частка, %"),
    ]

    def collect_data(self, period: DatePeriod) -> list[ViewRecord]:
        return self._source.views(period)

    def aggregate(self, data: list[ViewRecord], period: DatePeriod) -> list[dict[str, Cell]]:
        counts = Counter(genre for view in data for genre in view.genres)
        total = sum(counts.values()) or 1
        ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
        return [
            {"genre": genre, "views": count, "share": round(count / total * PERCENT, DECIMALS)}
            for genre, count in ranked
        ]

    def chart_spec(self) -> Chart:
        return Chart(x_key="genre", series=[Series("views", "Переглядів", "bar")])
