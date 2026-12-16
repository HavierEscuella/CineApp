"""Template Method tests on fixed data, and Adapter tests with mocks."""

from datetime import date, datetime
from unittest.mock import Mock

import pytest

from app.core.clients import SandboxCardProcessor
from app.domain.enums import MediaKind, PlanType
from app.domain.notifications import EmailChannelAdapter, PushChannelAdapter, Recipient
from app.domain.payments import CardPaymentAdapter, PaymentRequest
from app.domain.period import DatePeriod
from app.domain.reports import (
    PaymentRecord,
    PopularGenresReport,
    PopularTitlesReport,
    ReportGenerator,
    SubscriptionIncomeReport,
    UserActivityReport,
    ViewRecord,
)

PERIOD = DatePeriod(date(2026, 3, 1), date(2026, 3, 14))


def view(
    user: int, media: int, title: str, day: int, seconds: int, genres: tuple[str, ...] = ("Драма",)
) -> ViewRecord:
    return ViewRecord(
        user, media, title, MediaKind.FILM, genres, datetime(2026, 3, day, 20), seconds
    )


class FakeSource:
    def views(self, period: DatePeriod) -> list[ViewRecord]:
        return [
            view(1, 10, "Dune", 2, 3600, ("Фантастика", "Драма")),
            view(2, 10, "Dune", 3, 7200, ("Фантастика", "Драма")),
            view(1, 11, "Heat", 9, 1800, ("Бойовик",)),
        ]

    def payments(self, period: DatePeriod) -> list[PaymentRecord]:
        return [
            PaymentRecord(1, datetime(2026, 2, 20), 199, PlanType.PREMIUM),
            PaymentRecord(2, datetime(2026, 3, 2), 199, PlanType.PREMIUM),
            PaymentRecord(1, datetime(2026, 3, 5), 199, PlanType.PREMIUM),
        ]


def test_popular_titles_ranks_by_views() -> None:
    report = PopularTitlesReport(FakeSource()).generate(PERIOD)

    assert report.rows[0] == {
        "title": "Dune",
        "kind": "FILM",
        "views": 2,
        "viewers": 2,
        "hours": 3.0,
    }
    assert report.rows[1]["title"] == "Heat"
    assert report.chart.points == report.rows


def test_popular_genres_counts_every_genre_of_a_view() -> None:
    rows = PopularGenresReport(FakeSource()).generate(PERIOD).rows

    assert rows[0] == {"genre": "Драма", "views": 2, "share": 40.0}
    assert {row["genre"] for row in rows} == {"Драма", "Фантастика", "Бойовик"}


def test_user_activity_groups_by_week() -> None:
    rows = UserActivityReport(FakeSource()).generate(PERIOD).rows

    assert rows[0]["views"] == 0 and rows[0]["hours_per_user"] == 0.0
    assert rows[1] == {"week": "2026-03-02", "active_users": 2, "views": 2, "hours_per_user": 1.5}
    assert rows[2]["views"] == 1


def test_subscription_income_sums_per_month() -> None:
    rows = SubscriptionIncomeReport(FakeSource()).generate(PERIOD).rows

    assert rows == [
        {"month": "2026-02", "payments": 1, "subscribers": 1, "income": 199},
        {"month": "2026-03", "payments": 2, "subscribers": 2, "income": 398},
    ]


def test_overriding_generate_is_forbidden() -> None:
    with pytest.raises(TypeError):

        class Broken(ReportGenerator):  # noqa: F811
            def generate(self, period: DatePeriod):  # type: ignore[no-untyped-def, override]
                return None


def test_card_adapter_converts_amount_and_maps_success() -> None:
    client = Mock()
    client.create_charge.return_value = {"id": "ch_1", "status": "succeeded"}

    result = CardPaymentAdapter(client).charge(PaymentRequest(1, 199, "Premium", "tok_ok"))

    client.create_charge.assert_called_once_with(
        amount_minor=19900, currency="UAH", source="tok_ok", description="Premium"
    )
    assert result.success and result.reference == "ch_1"


def test_card_adapter_maps_decline_from_sandbox() -> None:
    adapter = CardPaymentAdapter(SandboxCardProcessor())

    result = adapter.charge(PaymentRequest(1, 199, "Premium", "tok_fail_funds"))

    assert not result.success and result.reason == "card declined"


def test_email_and_push_adapters_call_their_clients() -> None:
    mail, push = Mock(), Mock()
    recipient = Recipient(user_id=4, email="a@b.c", display_name="<Ann>")

    EmailChannelAdapter(mail).send(recipient, "Hi")
    PushChannelAdapter(push).send(recipient, "Hi")

    assert mail.send_mail.call_args.kwargs["to"] == "a@b.c"
    assert "&lt;Ann&gt;" in mail.send_mail.call_args.kwargs["html"]
    push.send_to_token.assert_called_once_with("user-4", {"title": "CineApp", "body": "Hi"})
