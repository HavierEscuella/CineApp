"""Favourites, ratings, the title page viewer state and the recommendation Strategy."""

from fastapi.testclient import TestClient

from tests.integration.helpers import ApiUser
from tests.integration.library_helpers import find_title

FAVORITES = "/api/me/favorites"


def test_favorites_add_is_idempotent_and_listed(
    client: TestClient, user: ApiUser, seeded: None
) -> None:
    film = find_title(client, "Паразити")

    first = client.put(f"{FAVORITES}/{film['id']}", headers=user.headers)
    second = client.put(f"{FAVORITES}/{film['id']}", headers=user.headers)
    listed = client.get(FAVORITES, headers=user.headers).json()

    assert first.status_code == second.status_code == 204
    assert [item["title"] for item in listed] == ["Паразити"]


def test_remove_favorite_and_unknown_title(client: TestClient, user: ApiUser, seeded: None) -> None:
    film = find_title(client, "Паразити")
    client.put(f"{FAVORITES}/{film['id']}", headers=user.headers)

    removed = client.delete(f"{FAVORITES}/{film['id']}", headers=user.headers)

    assert removed.status_code == 204 and client.get(FAVORITES, headers=user.headers).json() == []
    assert client.put(f"{FAVORITES}/9999", headers=user.headers).status_code == 404
    assert client.delete(f"{FAVORITES}/9999", headers=user.headers).status_code == 204


def test_favorites_need_authentication(client: TestClient, seeded: None) -> None:
    assert client.get(FAVORITES).status_code == 401


def test_rating_is_saved_updated_and_averaged(
    client: TestClient, user: ApiUser, admin: ApiUser, seeded: None
) -> None:
    film = find_title(client, "Паразити")
    url = f"/api/media/{film['id']}/rating"

    client.put(url, json={"score": 8}, headers=user.headers)
    client.put(url, json={"score": 10}, headers=user.headers)
    result = client.put(url, json={"score": 6}, headers=admin.headers).json()

    assert result == {"my_rating": 6, "user_rating": 8.0, "votes": 2}
    detail = client.get(f"/api/media/{film['id']}", headers=user.headers).json()
    assert detail["viewer"]["my_rating"] == 10
    assert detail["user_rating"] == 8.0 and detail["votes"] == 2


def test_rating_validation_removal_and_unknown_title(
    client: TestClient, user: ApiUser, seeded: None
) -> None:
    film = find_title(client, "Паразити")
    url = f"/api/media/{film['id']}/rating"

    assert client.put(url, json={"score": 11}, headers=user.headers).status_code == 422
    assert client.put(url, json={"score": 0}, headers=user.headers).status_code == 422
    assert (
        client.put("/api/media/9999/rating", json={"score": 5}, headers=user.headers).status_code
        == 404
    )
    client.put(url, json={"score": 7}, headers=user.headers)
    removed = client.delete(url, headers=user.headers).json()
    assert removed == {"my_rating": None, "user_rating": None, "votes": 0}


def test_title_page_shows_viewer_state_only_for_signed_in_users(
    client: TestClient, user: ApiUser, seeded: None
) -> None:
    film = find_title(client, "Паразити")
    client.put(f"{FAVORITES}/{film['id']}", headers=user.headers)
    view = client.post(
        "/api/playback/start", json={"media_id": film["id"]}, headers=user.headers
    ).json()["view_id"]
    client.post(f"/api/playback/{view}/progress", json={"position_sec": 300}, headers=user.headers)

    guest = client.get(f"/api/media/{film['id']}").json()
    mine = client.get(f"/api/media/{film['id']}", headers=user.headers).json()

    assert guest["viewer"] is None
    assert mine["viewer"] == {
        "is_favorite": True,
        "my_rating": None,
        "resume_episode_id": None,
        "resume_position_sec": 300,
    }


def test_guest_gets_popular_recommendations(client: TestClient, seeded: None) -> None:
    items = client.get("/api/recommendations", params={"limit": 5}).json()

    assert len(items) == 5 and {item["strategy"] for item in items} == {"popular"}
    scores = [item["score"] for item in items]
    assert scores == sorted(scores, reverse=True)


def test_profile_genres_switch_to_the_favorite_genres_strategy(
    client: TestClient, user: ApiUser, seeded: None
) -> None:
    genres = {g["name"]: g["id"] for g in client.get("/api/genres").json()}
    client.put(
        "/api/me/profile", json={"favorite_genre_ids": [genres["Мультфільм"]]}, headers=user.headers
    )

    items = client.get("/api/recommendations", params={"limit": 3}, headers=user.headers).json()

    assert items[0]["strategy"] == "favorite-genres"
    assert items[0]["media"]["title"] in {"Вальц з Баширом", "Корпорація монстрів"}


def test_watching_history_switches_to_watched_genres_and_hides_watched_titles(
    client: TestClient, user: ApiUser, seeded: None
) -> None:
    film = find_title(client, "Корпорація монстрів")
    view = client.post("/api/playback/start", json={"media_id": film["id"]}, headers=user.headers)
    client.post(
        f"/api/playback/{view.json()['view_id']}/progress",
        json={"position_sec": 60},
        headers=user.headers,
    )

    items = client.get("/api/recommendations", headers=user.headers).json()

    assert items[0]["strategy"] == "watched-genres"
    assert film["id"] not in [item["media"]["id"] for item in items]
    watched = {"Мультфільм", "Комедія", "Пригоди"}
    best = items[0]["media"]
    assert watched & {genre["name"] for genre in best["genres"]}
