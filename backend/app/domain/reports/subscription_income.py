"""R4: income from subscriptions per month."""

from collections import defaultdict

from app.domain.period import DatePeriod
from app.domain.reports.base import Cell, Chart, Column, PaymentRecord, ReportGenerator, Series


class SubscriptionIncomeReport(ReportGenerator):
    """Template Method: ConcreteClass."""

    title = "Доходи від підписок"
    columns = [
        Column("month", "Місяць"),
        Column("payments", "Платежів"),
        Column("subscribers", "Платників"),
        Column("income", "Дохід, грн"),
    ]

    def collect_data(self, period: DatePeriod) -> list[PaymentRecord]:
        return self._source.payments(period)

    def aggregate(self, data: list[PaymentRecord], period: DatePeriod) -> list[dict[str, Cell]]:
        by_month: dict[str, list[PaymentRecord]] = defaultdict(list)
        for payment in data:
            by_month[payment.paid_at.strftime("%Y-%m")].append(payment)
        return [
            {
                "month": month,
                "payments": len(items),
                "subscribers": len({item.user_id for item in items}),
                "income": sum(item.amount_uah for item in items),
            }
            for month, items in sorted(by_month.items())
        ]

    def chart_spec(self) -> Chart:
        return Chart(
            x_key="month",
            series=[
                Series("income", "Дохід, грн", "bar"),
                Series("payments", "Платежів", "line"),
            ],
        )
