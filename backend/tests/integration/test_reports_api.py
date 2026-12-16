"""Reports R1-R4 over HTTP on data created through the real API."""

from fastapi.testclient import TestClient

from tests.integration.helpers import ApiUser, create_user
from tests.integration.library_helpers import find_title


def watch(client: TestClient, user: ApiUser, title: str, seconds: int) -> None:
    film = find_title(client, title)
    view = client.post("/api/playback/start", json={"media_id": film["id"]}, headers=user.headers)
    client.post(
        f"/api/playback/{view.json()['view_id']}/progress",
        json={"position_sec": 100, "watched_delta_sec": seconds},
        headers=user.headers,
    )


def test_reports_are_admin_only(client: TestClient, user: ApiUser) -> None:
    for name in ("popular-titles", "popular-genres", "user-activity", "subscription-income"):
        assert client.get(f"/api/reports/{name}").status_code == 401
        assert client.get(f"/api/reports/{name}", headers=user.headers).status_code == 403


def test_popular_titles_and_genres_count_views(
    client: TestClient, user: ApiUser, admin: ApiUser, seeded: None
) -> None:
    other = create_user(client, "other@example.com")
    watch(client, user, "Паразити", 60)
    watch(client, other, "Паразити", 60)
    watch(client, user, "Темний лицар", 30)

    titles = client.get("/api/reports/popular-titles", headers=admin.headers).json()
    genres = client.get("/api/reports/popular-genres", headers=admin.headers).json()

    assert titles["rows"][0]["title"] == "Паразити" and titles["rows"][0]["viewers"] == 2
    assert {"from", "to"} <= set(titles["period"]) and titles["chart"]["x_key"] == "title"
    assert genres["rows"][0]["genre"] == "Драма" and genres["rows"][0]["views"] == 3


def test_user_activity_counts_this_week(
    client: TestClient, user: ApiUser, admin: ApiUser, seeded: None
) -> None:
    watch(client, user, "Паразити", 3600)

    report = client.get("/api/reports/user-activity", headers=admin.headers).json()

    this_week = report["rows"][-1]
    assert this_week["active_users"] == 1 and this_week["hours_per_user"] == 0.0
    assert sum(row["views"] for row in report["rows"]) == 1


def test_subscription_income_sums_paid_payments_only(
    client: TestClient, user: ApiUser, admin: ApiUser
) -> None:
    client.post("/api/me/subscription", json={"card_token": "tok_fail"}, headers=user.headers)
    client.post("/api/me/subscription", json={"card_token": "tok_ok"}, headers=user.headers)

    report = client.get("/api/reports/subscription-income", headers=admin.headers).json()

    assert [row["income"] for row in report["rows"]] == [199]
    assert report["rows"][0]["payments"] == 1


def test_period_validation(client: TestClient, admin: ApiUser) -> None:
    bad = client.get(
        "/api/reports/popular-titles",
        params={"from": "2026-02-01", "to": "2026-01-01"},
        headers=admin.headers,
    )
    long = client.get(
        "/api/reports/popular-titles",
        params={"from": "2020-01-01", "to": "2026-01-01"},
        headers=admin.headers,
    )

    assert bad.status_code == 422 and long.status_code == 422


def test_empty_period_returns_empty_rows(client: TestClient, admin: ApiUser) -> None:
    report = client.get("/api/reports/popular-genres", headers=admin.headers).json()

    assert report["rows"] == [] and report["chart"]["points"] == []
