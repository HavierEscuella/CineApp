"""R1: the most popular films and series by number of views."""

from collections import defaultdict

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

TOP_SIZE = 10
DECIMALS = 1


class PopularTitlesReport(ReportGenerator):
    """Template Method: ConcreteClass."""

    title = "Найпопулярніші фільми та серіали"
    columns = [
        Column("title", "Назва"),
        Column("kind", "Тип"),
        Column("views", "Переглядів"),
        Column("viewers", "Глядачів"),
        Column("hours", "Годин перегляду"),
    ]

    def collect_data(self, period: DatePeriod) -> list[ViewRecord]:
        return self._source.views(period)

    def aggregate(self, data: list[ViewRecord], period: DatePeriod) -> list[dict[str, Cell]]:
        by_media: dict[int, list[ViewRecord]] = defaultdict(list)
        for view in data:
            by_media[view.media_id].append(view)
        ranked = sorted(by_media.values(), key=lambda views: (-len(views), views[0].title))
        return [self._row(views) for views in ranked[:TOP_SIZE]]

    def chart_spec(self) -> Chart:
        return Chart(x_key="title", series=[Series("views", "Переглядів", "bar")])

    @staticmethod
    def _row(views: list[ViewRecord]) -> dict[str, Cell]:
        seconds = sum(view.watched_seconds for view in views)
        return {
            "title": views[0].title,
            "kind": views[0].kind.value,
            "views": len(views),
            "viewers": len({view.user_id for view in views}),
            "hours": round(seconds / SECONDS_IN_HOUR, DECIMALS),
        }
