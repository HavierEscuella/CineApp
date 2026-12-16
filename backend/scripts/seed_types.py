"""Seed data shapes."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class FilmSeed:
    title: str
    year: int
    country: str
    rating: float
    genres: list[str]
    duration_min: int
    description: str
    is_premium: bool = False


@dataclass(frozen=True)
class SeriesSeed:
    title: str
    year: int
    country: str
    rating: float
    genres: list[str]
    description: str
    episode_minutes: int
    seasons: list[int] = field(default_factory=list)  # episodes per season
    is_premium: bool = False
