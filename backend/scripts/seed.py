"""Idempotent seed: admin account, genres, demo catalog and the subscription plans info.

Run with `python -m scripts.seed`; it does nothing if the data already exists.
"""

import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.domain.enums import MediaKind, Quality, Role
from app.models import Episode, Genre, Media, Season, User
from scripts.seed_catalog import FILMS, GENRES, SERIES, VIDEOS
from scripts.seed_types import FilmSeed, SeriesSeed

logger = logging.getLogger(__name__)
POSTER = "https://picsum.photos/seed/{seed}/300/450"


def seed_admin(session: Session, settings: Settings) -> None:
    email = settings.admin_email.lower()
    if session.scalar(select(User).where(User.email == email)) is None:
        session.add(
            User(
                email=email,
                password_hash=hash_password(settings.admin_password),
                display_name="Адміністратор",
                role=Role.ADMIN,
            )
        )


def seed_genres(session: Session) -> dict[str, Genre]:
    existing = {genre.name: genre for genre in session.scalars(select(Genre))}
    for name in GENRES:
        if name not in existing:
            existing[name] = Genre(name=name)
            session.add(existing[name])
    session.flush()
    return existing


def _film(seed: FilmSeed, index: int, genres: dict[str, Genre]) -> Media:
    return Media(
        kind=MediaKind.FILM,
        title=seed.title,
        description=seed.description,
        year=seed.year,
        country=seed.country,
        poster_url=POSTER.format(seed=f"cine-film-{index}"),
        rating=seed.rating,
        is_premium=seed.is_premium,
        max_quality=Quality.P2160 if seed.is_premium else Quality.P1080,
        duration_min=seed.duration_min,
        video_url=VIDEOS[index % len(VIDEOS)],
        genres=[genres[name] for name in seed.genres],
    )


def _series(seed: SeriesSeed, index: int, genres: dict[str, Genre]) -> Media:
    media = Media(
        kind=MediaKind.SERIES,
        title=seed.title,
        description=seed.description,
        year=seed.year,
        country=seed.country,
        poster_url=POSTER.format(seed=f"cine-series-{index}"),
        rating=seed.rating,
        is_premium=seed.is_premium,
        max_quality=Quality.P2160 if seed.is_premium else Quality.P1080,
        genres=[genres[name] for name in seed.genres],
    )
    for season_number, episodes in enumerate(seed.seasons, start=1):
        season = Season(number=season_number, title=f"Сезон {season_number}")
        for number in range(1, episodes + 1):
            season.episodes.append(
                Episode(
                    number=number,
                    title=f"Серія {number}",
                    duration_min=seed.episode_minutes,
                    video_url=VIDEOS[(index + number) % len(VIDEOS)],
                )
            )
        media.seasons.append(season)
    return media


def seed_catalog(session: Session, genres: dict[str, Genre]) -> None:
    if session.scalar(select(Media.id).limit(1)) is not None:
        return
    for index, film in enumerate(FILMS):
        session.add(_film(film, index, genres))
    for index, series in enumerate(SERIES):
        session.add(_series(series, index, genres))


def seed(session: Session, settings: Settings) -> None:
    seed_admin(session, settings)
    seed_catalog(session, seed_genres(session))
    session.commit()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    with SessionLocal() as db_session:
        seed(db_session, get_settings())
    logger.info("Seed finished")
