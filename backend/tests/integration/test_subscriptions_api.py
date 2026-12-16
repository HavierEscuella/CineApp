"""Plans, buying and cancelling Premium (Facade + payment Adapter) and the expiry job."""

from datetime import timedelta

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.time import utc_now
from app.models import Notification, Subscription
from tests.integration.helpers import ApiUser

SUBSCRIPTION = "/api/me/subscription"
GOOD_CARD = {"card_token": "tok_visa"}
BAD_CARD = {"card_token": "tok_fail_funds"}


def test_plans_describe_free_and_premium(client: TestClient) -> None:
    plans = {plan["type"]: plan for plan in client.get("/api/plans").json()}

    assert plans["FREE"]["has_ads"] and plans["FREE"]["max_quality"] == "720p"
    assert not plans["PREMIUM"]["has_ads"] and plans["PREMIUM"]["max_quality"] == "2160p"
    assert plans["PREMIUM"]["price_uah"] == 199


def test_new_user_has_the_free_plan(client: TestClient, user: ApiUser) -> None:
    body = client.get(SUBSCRIPTION, headers=user.headers).json()

    assert body["plan"]["type"] == "FREE" and body["subscription"] is None


def test_subscribe_activates_premium_and_notifies(
    client: TestClient, user: ApiUser, db_session: Session
) -> None:
    response = client.post(SUBSCRIPTION, json=GOOD_CARD, headers=user.headers)

    assert response.status_code == 201 and response.json()["status"] == "ACTIVE"
    assert client.get(SUBSCRIPTION, headers=user.headers).json()["plan"]["type"] == "PREMIUM"
    messages = [n.message for n in db_session.query(Notification).filter_by(user_id=user.id)]
    assert any("Преміум активний" in message for message in messages)
    payments = client.get("/api/me/payments", headers=user.headers).json()
    assert payments[0]["status"] == "PAID" and payments[0]["amount_uah"] == 199


def test_declined_card_returns_400_and_records_failed_payment(
    client: TestClient, user: ApiUser
) -> None:
    response = client.post(SUBSCRIPTION, json=BAD_CARD, headers=user.headers)

    assert response.status_code == 400 and "declined" in response.json()["detail"]
    assert client.get(SUBSCRIPTION, headers=user.headers).json()["plan"]["type"] == "FREE"
    assert client.get("/api/me/payments", headers=user.headers).json()[0]["status"] == "FAILED"


def test_second_subscription_returns_409(client: TestClient, user: ApiUser) -> None:
    client.post(SUBSCRIPTION, json=GOOD_CARD, headers=user.headers)

    assert client.post(SUBSCRIPTION, json=GOOD_CARD, headers=user.headers).status_code == 409


def test_subscription_endpoints_need_authentication(client: TestClient) -> None:
    assert client.post(SUBSCRIPTION, json=GOOD_CARD).status_code == 401
    assert client.get("/api/me/payments").status_code == 401


def test_cancel_keeps_premium_until_the_end_of_the_period(
    client: TestClient, user: ApiUser
) -> None:
    client.post(SUBSCRIPTION, json=GOOD_CARD, headers=user.headers)

    cancelled = client.delete(SUBSCRIPTION, headers=user.headers)

    assert cancelled.json()["status"] == "CANCELLED"
    assert client.get(SUBSCRIPTION, headers=user.headers).json()["plan"]["type"] == "PREMIUM"
    assert client.delete(SUBSCRIPTION, headers=user.headers).status_code == 400


def test_cancel_without_subscription_returns_400(client: TestClient, user: ApiUser) -> None:
    assert client.delete(SUBSCRIPTION, headers=user.headers).status_code == 400


def test_expiry_job_warns_once_and_then_closes_lapsed(
    client: TestClient, user: ApiUser, admin: ApiUser, db_session: Session
) -> None:
    client.post(SUBSCRIPTION, json=GOOD_CARD, headers=user.headers)
    subscription = db_session.query(Subscription).one()
    subscription.expires_at = utc_now() + timedelta(days=1)
    db_session.commit()

    first = client.post("/api/admin/subscriptions/process", headers=admin.headers).json()
    second = client.post("/api/admin/subscriptions/process", headers=admin.headers).json()
    subscription.expires_at = utc_now() - timedelta(minutes=1)
    db_session.commit()
    third = client.post("/api/admin/subscriptions/process", headers=admin.headers).json()

    assert first == {"warned": 1, "expired": 0} and second == {"warned": 0, "expired": 0}
    assert third == {"warned": 0, "expired": 1}
    assert client.get(SUBSCRIPTION, headers=user.headers).json()["plan"]["type"] == "FREE"
    listed = client.get("/api/admin/subscriptions", headers=admin.headers).json()
    assert listed[0]["status"] == "EXPIRED"


def test_admin_subscription_endpoints_are_forbidden_for_users(
    client: TestClient, user: ApiUser
) -> None:
    assert client.get("/api/admin/subscriptions", headers=user.headers).status_code == 403
    assert client.post("/api/admin/subscriptions/process", headers=user.headers).status_code == 403
