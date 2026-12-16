"""Admin catalog management: genres, titles, seasons, episodes and the new-release Observer."""

from typing import Any

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Notification
from tests.integration.helpers import ApiUser, create_user

FILM: dict[str, Any] = {
    "kind": "FILM",
    "title": "Новинка",
    "description": "Опис",
    "year": 2025,
    "country": "Україна",
    "rating": 7.5,
    "duration_min": 100,
    "video_url": "https://video.test/new.mp4",
    "genre_ids": [],
}
SERIES: dict[str, Any] = {
    "kind": "SERIES",
    "title": "Серіал",
    "year": 2024,
    "country": "США",
    "genre_ids": [],
}


def make_genre(client: TestClient, admin: ApiUser, name: str = "Нуар") -> int:
    response = client.post("/api/admin/genres", json={"name": name}, headers=admin.headers)
    assert response.status_code == 201, response.text
    return int(response.json()["id"])


def test_admin_endpoints_are_forbidden_for_regular_users(client: TestClient, user: ApiUser) -> None:
    assert client.post("/api/admin/genres", json={"name": "X"}).status_code == 401
    assert client.post("/api/admin/media", json=FILM, headers=user.headers).status_code == 403


def test_genre_crud_and_duplicates(client: TestClient, admin: ApiUser) -> None:
    genre_id = make_genre(client, admin)

    duplicate = client.post("/api/admin/genres", json={"name": "Нуар"}, headers=admin.headers)
    renamed = client.put(
        f"/api/admin/genres/{genre_id}", json={"name": "Неонуар"}, headers=admin.headers
    )
    deleted = client.delete(f"/api/admin/genres/{genre_id}", headers=admin.headers)

    assert duplicate.status_code == 409 and renamed.json()["name"] == "Неонуар"
    assert deleted.status_code == 204
    assert client.delete(f"/api/admin/genres/{genre_id}", headers=admin.headers).status_code == 404


def test_create_update_delete_film(client: TestClient, admin: ApiUser) -> None:
    genre_id = make_genre(client, admin)

    created = client.post(
        "/api/admin/media", json={**FILM, "genre_ids": [genre_id]}, headers=admin.headers
    )
    media_id = created.json()["id"]
    updated = client.put(
        f"/api/admin/media/{media_id}", json={**FILM, "title": "Нова назва"}, headers=admin.headers
    )

    assert created.status_code == 201 and created.json()["genres"][0]["name"] == "Нуар"
    assert updated.json()["title"] == "Нова назва"
    assert client.delete(f"/api/admin/media/{media_id}", headers=admin.headers).status_code == 204
    assert client.get(f"/api/media/{media_id}").status_code == 404


def test_film_without_video_and_series_with_video_are_rejected(
    client: TestClient, admin: ApiUser
) -> None:
    no_video = {**FILM, "video_url": None}
    series_with_video = {**SERIES, "video_url": "https://v.test/x.mp4"}

    assert client.post("/api/admin/media", json=no_video, headers=admin.headers).status_code == 422
    response = client.post("/api/admin/media", json=series_with_video, headers=admin.headers)
    assert response.status_code == 422


def test_unknown_genre_and_kind_change_are_rejected(client: TestClient, admin: ApiUser) -> None:
    bad_genre = client.post(
        "/api/admin/media", json={**FILM, "genre_ids": [999]}, headers=admin.headers
    )
    media_id = client.post("/api/admin/media", json=FILM, headers=admin.headers).json()["id"]
    kind_change = client.put(f"/api/admin/media/{media_id}", json=SERIES, headers=admin.headers)

    assert bad_genre.status_code == 422 and kind_change.status_code == 422


def test_series_structure_seasons_and_episodes(client: TestClient, admin: ApiUser) -> None:
    media_id = client.post("/api/admin/media", json=SERIES, headers=admin.headers).json()["id"]
    season = client.post(
        f"/api/admin/media/{media_id}/seasons", json={"number": 1}, headers=admin.headers
    )
    season_id = season.json()["id"]
    episode_body = {
        "number": 1,
        "title": "Пілот",
        "duration_min": 45,
        "video_url": "https://v.test/1.mp4",
    }
    episode = client.post(
        f"/api/admin/seasons/{season_id}/episodes", json=episode_body, headers=admin.headers
    )

    detail = client.get(f"/api/media/{media_id}").json()

    assert season.status_code == 201 and episode.status_code == 201
    assert detail["total_duration_min"] == 45 and detail["playable_count"] == 1
    duplicate = client.post(
        f"/api/admin/seasons/{season_id}/episodes", json=episode_body, headers=admin.headers
    )
    assert duplicate.status_code == 409
    again = client.post(
        f"/api/admin/media/{media_id}/seasons", json={"number": 1}, headers=admin.headers
    )
    assert again.status_code == 409


def test_update_and_delete_season_and_episode(client: TestClient, admin: ApiUser) -> None:
    media_id = client.post("/api/admin/media", json=SERIES, headers=admin.headers).json()["id"]
    season_id = client.post(
        f"/api/admin/media/{media_id}/seasons", json={"number": 1}, headers=admin.headers
    ).json()["id"]
    body = {"number": 1, "title": "E", "duration_min": 30, "video_url": "u"}
    episode_id = client.post(
        f"/api/admin/seasons/{season_id}/episodes", json=body, headers=admin.headers
    ).json()["id"]

    season = client.put(
        f"/api/admin/seasons/{season_id}", json={"number": 2, "title": "Два"}, headers=admin.headers
    )
    episode = client.put(
        f"/api/admin/episodes/{episode_id}", json={**body, "title": "Нова"}, headers=admin.headers
    )

    assert season.json()["number"] == 2 and episode.json()["title"] == "Нова"
    assert (
        client.delete(f"/api/admin/episodes/{episode_id}", headers=admin.headers).status_code == 204
    )
    assert (
        client.delete(f"/api/admin/seasons/{season_id}", headers=admin.headers).status_code == 204
    )
    assert (
        client.put("/api/admin/seasons/999", json={"number": 1}, headers=admin.headers).status_code
        == 404
    )


def test_seasons_cannot_be_added_to_a_film(client: TestClient, admin: ApiUser) -> None:
    media_id = client.post("/api/admin/media", json=FILM, headers=admin.headers).json()["id"]

    response = client.post(
        f"/api/admin/media/{media_id}/seasons", json={"number": 1}, headers=admin.headers
    )

    assert response.status_code == 422


def test_new_title_notifies_viewers_who_like_its_genres(
    client: TestClient, admin: ApiUser, db_session: Session
) -> None:
    genre_id = make_genre(client, admin)
    fan = create_user(client, "fan@example.com")
    other = create_user(client, "other@example.com")
    client.put("/api/me/profile", json={"favorite_genre_ids": [genre_id]}, headers=fan.headers)

    client.post("/api/admin/media", json={**FILM, "genre_ids": [genre_id]}, headers=admin.headers)

    messages = lambda user_id: [  # noqa: E731
        n.message for n in db_session.query(Notification).filter_by(user_id=user_id)
    ]
    assert any("Новинка" in message for message in messages(fan.id))
    assert messages(other.id) == []
