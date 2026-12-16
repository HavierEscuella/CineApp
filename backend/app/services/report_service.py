"""Report use cases and the repository-backed ReportDataSource."""

from dataclasses import asdict

from app.domain.period import DatePeriod
from app.domain.reports import (
    PaymentRecord,
    PopularGenresReport,
    PopularTitlesReport,
    Report,
    ReportDataSource,
    ReportGenerator,
    SubscriptionIncomeReport,
    UserActivityReport,
    ViewRecord,
)
from app.repositories.report_repository import ViewReportRepository
from app.repositories.subscription_repository import PaymentRepository
from app.schemas.report import ChartOut, ColumnOut, PeriodOut, ReportOut, SeriesOut


class RepositoryReportSource:
    """Implements domain.reports.ReportDataSource."""

    def __init__(self, views: ViewReportRepository, payments: PaymentRepository) -> None:
        self._views = views
        self._payments = payments

    def views(self, period: DatePeriod) -> list[ViewRecord]:
        logs = self._views.views_between(period.start_datetime, period.end_datetime)
        return [
            ViewRecord(
                user_id=log.user_id,
                media_id=log.media_id,
                title=log.media.title,
                kind=log.media.kind,
                genres=tuple(sorted(genre.name for genre in log.media.genres)),
                started_at=log.started_at,
                watched_seconds=log.watched_seconds,
            )
            for log in logs
        ]

    def payments(self, period: DatePeriod) -> list[PaymentRecord]:
        paid = self._payments.paid_between(period.start_datetime, period.end_datetime)
        return [
            PaymentRecord(item.user_id, item.paid_at, item.amount_uah, item.plan) for item in paid
        ]


def present_report(report: Report) -> ReportOut:
    return ReportOut(
        title=report.title,
        period=PeriodOut(start=report.period.start, end=report.period.end),
        columns=[ColumnOut(**asdict(column)) for column in report.columns],
        rows=report.rows,
        chart=ChartOut(
            x_key=report.chart.x_key,
            series=[SeriesOut(**asdict(series)) for series in report.chart.series],
            points=report.chart.points,
        ),
    )


class ReportService:
    def __init__(self, source: ReportDataSource) -> None:
        self._source = source

    def popular_titles(self, period: DatePeriod) -> ReportOut:
        return self._run(PopularTitlesReport(self._source), period)

    def popular_genres(self, period: DatePeriod) -> ReportOut:
        return self._run(PopularGenresReport(self._source), period)

    def user_activity(self, period: DatePeriod) -> ReportOut:
        return self._run(UserActivityReport(self._source), period)

    def subscription_income(self, period: DatePeriod) -> ReportOut:
        return self._run(SubscriptionIncomeReport(self._source), period)

    @staticmethod
    def _run(generator: ReportGenerator, period: DatePeriod) -> ReportOut:
        return present_report(generator.generate(period))
