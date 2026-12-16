"""Registration, login, roles, profile and notifications over HTTP."""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Genre, Notification
from tests.integration.helpers import DEFAULT_PASSWORD, ApiUser

CREDENTIALS = {"email": "new@example.com", "password": DEFAULT_PASSWORD, "display_name": "New"}


def test_register_returns_user_without_password(client: TestClient) -> None:
    response = client.post("/api/auth/register", json=CREDENTIALS)

    assert response.status_code == 201
    assert response.json()["role"] == "USER" and "password" not in response.text


def test_duplicate_email_returns_409(client: TestClient) -> None:
    client.post("/api/auth/register", json=CREDENTIALS)

    assert client.post("/api/auth/register", json=CREDENTIALS).status_code == 409


def test_short_password_returns_422(client: TestClient) -> None:
    body = {**CREDENTIALS, "password": "short"}

    assert client.post("/api/auth/register", json=body).status_code == 422


def test_login_with_wrong_password_returns_401(client: TestClient, user: ApiUser) -> None:
    body = {"email": user.email, "password": "wrong-password"}

    assert client.post("/api/auth/login", json=body).status_code == 401


def test_me_requires_a_token(client: TestClient) -> None:
    assert client.get("/api/me").status_code == 401
    assert client.get("/api/me", headers={"Authorization": "Bearer garbage"}).status_code == 401


def test_me_returns_current_user(client: TestClient, user: ApiUser) -> None:
    body = client.get("/api/me", headers=user.headers).json()

    assert body["email"] == user.email and body["profile"] is None


def test_profile_is_saved_with_favourite_genres(
    client: TestClient, user: ApiUser, db_session: Session
) -> None:
    genre = Genre(name="Драма")
    db_session.add(genre)
    db_session.commit()
    payload = {"country": "UA", "preferred_quality": "720p", "favorite_genre_ids": [genre.id]}

    response = client.put("/api/me/profile", json=payload, headers=user.headers)

    assert response.status_code == 200
    assert response.json()["favorite_genres"] == [{"id": genre.id, "name": "Драма"}]
    assert client.get("/api/me", headers=user.headers).json()["profile"]["country"] == "UA"


def test_profile_rejects_unknown_genre_and_future_birth_date(
    client: TestClient, user: ApiUser
) -> None:
    unknown = client.put(
        "/api/me/profile", json={"favorite_genre_ids": [999]}, headers=user.headers
    )
    future = client.put("/api/me/profile", json={"birth_date": "2999-01-01"}, headers=user.headers)

    assert unknown.status_code == 422 and future.status_code == 422


def test_admin_endpoints_need_admin_role(client: TestClient, user: ApiUser, admin: ApiUser) -> None:
    assert client.get("/api/admin/users").status_code == 401
    assert client.get("/api/admin/users", headers=user.headers).status_code == 403
    page = client.get("/api/admin/users", headers=admin.headers).json()
    assert page["total"] == 2


def test_admin_cannot_remove_own_admin_role(client: TestClient, admin: ApiUser) -> None:
    response = client.patch(
        f"/api/admin/users/{admin.id}/role", json={"role": "USER"}, headers=admin.headers
    )

    assert response.status_code == 400


def test_admin_can_promote_a_user(client: TestClient, user: ApiUser, admin: ApiUser) -> None:
    response = client.patch(
        f"/api/admin/users/{user.id}/role", json={"role": "ADMIN"}, headers=admin.headers
    )

    assert response.json()["role"] == "ADMIN"
    missing = client.patch(
        "/api/admin/users/999/role", json={"role": "ADMIN"}, headers=admin.headers
    )
    assert missing.status_code == 404


def test_notifications_unread_counter_and_read(
    client: TestClient, user: ApiUser, admin: ApiUser, db_session: Session
) -> None:
    db_session.add_all(
        [Notification(user_id=user.id, message="a"), Notification(user_id=user.id, message="b")]
    )
    db_session.commit()

    page = client.get("/api/notifications", headers=user.headers).json()
    assert page["unread"] == 2 and page["total"] == 2
    first = page["items"][0]["id"]
    assert client.patch(f"/api/notifications/{first}/read", headers=user.headers).json()["is_read"]
    assert (
        client.patch(f"/api/notifications/{first}/read", headers=admin.headers).status_code == 404
    )
    assert client.patch("/api/notifications/read-all", headers=user.headers).json() == {
        "updated": 1
    }
