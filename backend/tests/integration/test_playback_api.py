"""Playback Facade: stream rules (Proxy, Decorator), progress (Observer) and history."""

from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Media, Notification
from tests.integration.helpers import ApiUser, create_user
from tests.integration.library_helpers import episode_ids, find_title

START = "/api/playback/start"


def start(client: TestClient, user: ApiUser, media_id: int, **extra: Any) -> dict[str, Any]:
    response = client.post(START, json={"media_id": media_id, **extra}, headers=user.headers)
    assert response.status_code == 201, response.text
    body: dict[str, Any] = response.json()
    return body


def test_start_requires_authentication(client: TestClient, seeded: None) -> None:
    assert client.post(START, json={"media_id": 1}).status_code == 401


def test_free_user_gets_720p_and_ads(client: TestClient, user: ApiUser, seeded: None) -> None:
    film = find_title(client, "Паразити")

    playback = start(client, user, film["id"], quality="2160p")

    assert playback["quality"] == "720p" and "1080p" not in playback["available_qualities"]
    assert playback["ad_breaks"][0]["at_sec"] == 0 and len(playback["ad_breaks"]) > 5
    assert playback["duration_sec"] == 132 * 60 and playback["subtitle"] is None


def test_premium_title_is_blocked_for_free_and_open_for_premium(
    client: TestClient, user: ApiUser, seeded: None
) -> None:
    dune = find_title(client, "Дюна")

    blocked = client.post(START, json={"media_id": dune["id"]}, headers=user.headers)
    client.post("/api/me/subscription", json={"card_token": "tok_ok"}, headers=user.headers)
    playback = start(client, user, dune["id"])

    assert blocked.status_code == 403
    assert playback["quality"] == "2160p" and playback["ad_breaks"] == []


def test_starting_increments_the_view_counter(
    client: TestClient, user: ApiUser, seeded: None, db_session: Session
) -> None:
    film = find_title(client, "Паразити")

    start(client, user, film["id"])
    start(client, user, film["id"])

    assert db_session.get(Media, film["id"]).view_count == 2  # type: ignore[union-attr]


def test_unknown_title_and_episode_return_404(
    client: TestClient, user: ApiUser, seeded: None
) -> None:
    series = find_title(client, "Шерлок")

    assert client.post(START, json={"media_id": 9999}, headers=user.headers).status_code == 404
    bad = client.post(
        START, json={"media_id": series["id"], "episode_id": 9999}, headers=user.headers
    )
    assert bad.status_code == 404


def test_series_starts_with_the_first_episode(
    client: TestClient, user: ApiUser, seeded: None
) -> None:
    series = find_title(client, "Шерлок")

    playback = start(client, user, series["id"])

    assert playback["episode_id"] == episode_ids(series)[0]
    assert playback["subtitle"].startswith("Сезон 1, серія 1")
    assert playback["next_episode_id"] == episode_ids(series)[1]


def test_progress_saves_resume_point_and_watched_time(
    client: TestClient, user: ApiUser, seeded: None
) -> None:
    film = find_title(client, "Паразити")
    view_id = start(client, user, film["id"])["view_id"]

    response = client.post(
        f"/api/playback/{view_id}/progress",
        json={"position_sec": 600, "watched_delta_sec": 30},
        headers=user.headers,
    )
    again = start(client, user, film["id"])

    assert response.json() == {"completed": False, "next_episode_id": None}
    assert again["resume_position_sec"] == 600
    history = client.get("/api/me/history", headers=user.headers).json()
    assert history[0]["media"]["title"] == "Паразити" and history[0]["position_sec"] == 600


def test_huge_watched_delta_is_capped_and_other_users_cannot_report(
    client: TestClient, user: ApiUser, seeded: None, db_session: Session
) -> None:
    from app.models import ViewLog

    film = find_title(client, "Паразити")
    view_id = start(client, user, film["id"])["view_id"]
    stranger = create_user(client, "stranger@example.com")

    client.post(
        f"/api/playback/{view_id}/progress",
        json={"position_sec": 10, "watched_delta_sec": 99999},
        headers=user.headers,
    )
    foreign = client.post(
        f"/api/playback/{view_id}/progress", json={"position_sec": 5}, headers=stranger.headers
    )

    assert db_session.get(ViewLog, view_id).watched_seconds == 120  # type: ignore[union-attr]
    assert foreign.status_code == 404


def test_finishing_a_film_notifies_once(
    client: TestClient, user: ApiUser, seeded: None, db_session: Session
) -> None:
    film = find_title(client, "Паразити")
    view_id = start(client, user, film["id"])["view_id"]
    near_end = {"position_sec": 132 * 60 - 60}

    first = client.post(f"/api/playback/{view_id}/progress", json=near_end, headers=user.headers)
    client.post(f"/api/playback/{view_id}/progress", json=near_end, headers=user.headers)

    assert first.json()["completed"] is True
    messages = [n.message for n in db_session.query(Notification).filter_by(user_id=user.id)]
    assert sum("Паразити" in message for message in messages) == 1
    assert start(client, user, film["id"])["resume_position_sec"] == 0


def test_finishing_an_episode_offers_the_next_one_and_resumes_from_it(
    client: TestClient, user: ApiUser, seeded: None
) -> None:
    series = find_title(client, "Шерлок")
    ids = episode_ids(series)
    view_id = start(client, user, series["id"])["view_id"]

    done = client.post(
        f"/api/playback/{view_id}/progress", json={"position_sec": 88 * 60}, headers=user.headers
    ).json()
    resumed = start(client, user, series["id"])

    assert done == {"completed": True, "next_episode_id": ids[1]}
    assert resumed["episode_id"] == ids[1]


def test_last_episode_has_no_next_and_finishes_the_series(
    client: TestClient, user: ApiUser, seeded: None, db_session: Session
) -> None:
    series = find_title(client, "Слуга народу")
    last = episode_ids(series)[-1]
    view_id = start(client, user, series["id"], episode_id=last)["view_id"]

    done = client.post(
        f"/api/playback/{view_id}/progress", json={"position_sec": 25 * 60}, headers=user.headers
    ).json()

    assert done["next_episode_id"] is None
    assert db_session.query(Notification).filter_by(user_id=user.id).count() == 1


def test_clear_history_removes_the_title(client: TestClient, user: ApiUser, seeded: None) -> None:
    film = find_title(client, "Паразити")
    view_id = start(client, user, film["id"])["view_id"]
    client.post(
        f"/api/playback/{view_id}/progress", json={"position_sec": 20}, headers=user.headers
    )

    deleted = client.delete(f"/api/me/history/{film['id']}", headers=user.headers)

    assert deleted.status_code == 204
    assert client.get("/api/me/history", headers=user.headers).json() == []
