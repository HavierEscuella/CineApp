"""API fixtures: a TestClient whose DB dependency points at the per-test SQLite database."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.api.deps import get_db
from app.core.config import Settings
from app.main import create_app
from scripts.seed import seed
from tests.integration.helpers import ApiUser, create_user


@pytest.fixture
def client(session_factory: sessionmaker[Session]) -> Iterator[TestClient]:
    app = create_app()

    def override_get_db() -> Iterator[Session]:
        session = session_factory()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def user(client: TestClient) -> ApiUser:
    return create_user(client, "user@example.com")


@pytest.fixture
def admin(client: TestClient, db_session: Session) -> ApiUser:
    return create_user(client, "admin@example.com", db_session=db_session, is_admin=True)


@pytest.fixture
def seeded(db_session: Session) -> None:
    seed(db_session, Settings(admin_email="seed@example.com"))
