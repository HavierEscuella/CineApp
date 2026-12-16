"""The ORM schema: tables, constraints and cascades."""

import pytest
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.domain.enums import MediaKind
from app.models import Episode, Favorite, Genre, Media, Season, User

EXPECTED_TABLES = {
    "users", "user_profiles", "profile_genres", "genres", "media", "media_genres", "seasons",
    "episodes", "subscriptions", "payments", "watch_history", "view_logs", "favorites",
    "ratings", "notifications",
}  # fmt: skip


def make_user(db: Session, email: str = "a@b.c") -> User:
    user = User(email=email, password_hash="x", display_name="A")
    db.add(user)
    db.flush()
    return user


def test_all_fifteen_tables_exist(db_session: Session) -> None:
    names = set(inspect(db_session.get_bind()).get_table_names())

    assert names == EXPECTED_TABLES


def test_deleting_series_cascades_to_seasons_and_episodes(db_session: Session) -> None:
    series = Media(kind=MediaKind.SERIES, title="S", year=2020, country="UA")
    series.seasons = [
        Season(number=1, episodes=[Episode(number=1, title="E", duration_min=40, video_url="u")])
    ]
    db_session.add(series)
    db_session.commit()

    db_session.delete(series)
    db_session.commit()

    assert db_session.query(Episode).count() == 0


def test_favorite_is_unique_per_user_and_media(db_session: Session) -> None:
    user = make_user(db_session)
    film = Media(
        kind=MediaKind.FILM, title="F", year=2020, country="UA", duration_min=90, video_url="u"
    )
    db_session.add(film)
    db_session.flush()
    db_session.add(Favorite(user_id=user.id, media_id=film.id))
    db_session.flush()

    db_session.add(Favorite(user_id=user.id, media_id=film.id))
    with pytest.raises(IntegrityError):
        db_session.flush()


def test_genre_name_is_unique(db_session: Session) -> None:
    db_session.add(Genre(name="Драма"))
    db_session.flush()

    db_session.add(Genre(name="Драма"))
    with pytest.raises(IntegrityError):
        db_session.flush()
