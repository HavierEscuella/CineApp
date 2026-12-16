"""Catalog schemas: cards, details, filters and admin input."""

from pydantic import BaseModel, Field, model_validator

from app.domain.catalog import MAX_YEAR, MIN_YEAR
from app.domain.enums import MediaKind, Quality
from app.schemas.common import OrmModel
from app.schemas.user import GenreOut

MAX_RATING = 10.0


class MediaCard(OrmModel):
    id: int
    kind: MediaKind
    title: str
    year: int
    country: str
    poster_url: str
    rating: float
    is_premium: bool
    genres: list[GenreOut]


class EpisodeOut(OrmModel):
    id: int
    number: int
    title: str
    duration_min: int


class SeasonOut(OrmModel):
    id: int
    number: int
    title: str
    episodes: list[EpisodeOut]


class ViewerState(BaseModel):
    """What the signed-in viewer already did with a title."""

    is_favorite: bool = False
    my_rating: int | None = None
    resume_episode_id: int | None = None
    resume_position_sec: int = 0


class MediaDetail(MediaCard):
    description: str
    max_quality: Quality
    total_duration_min: int
    playable_count: int
    view_count: int
    user_rating: float | None = None
    votes: int = 0
    seasons: list[SeasonOut]
    viewer: ViewerState | None = None


class CatalogFilters(BaseModel):
    genres: list[GenreOut]
    countries: list[str]
    min_year: int | None
    max_year: int | None


class GenreIn(BaseModel):
    name: str = Field(min_length=1, max_length=60)


class MediaIn(BaseModel):
    kind: MediaKind
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=5000)
    year: int = Field(ge=MIN_YEAR, le=MAX_YEAR)
    country: str = Field(min_length=1, max_length=80)
    poster_url: str = Field(default="", max_length=500)
    rating: float = Field(default=0.0, ge=0, le=MAX_RATING)
    is_premium: bool = False
    max_quality: Quality = Quality.P1080
    duration_min: int | None = Field(default=None, ge=1, le=1000)
    video_url: str | None = Field(default=None, max_length=500)
    genre_ids: list[int] = Field(default_factory=list)

    @model_validator(mode="after")
    def check_kind_fields(self) -> "MediaIn":
        is_film = self.kind == MediaKind.FILM
        if is_film and (self.duration_min is None or not self.video_url):
            raise ValueError("a film needs duration_min and video_url")
        if not is_film and (self.duration_min is not None or self.video_url):
            raise ValueError("a series keeps duration and video in its episodes")
        return self


class SeasonIn(BaseModel):
    number: int = Field(ge=1, le=100)
    title: str = Field(default="", max_length=200)


class EpisodeIn(BaseModel):
    number: int = Field(ge=1, le=1000)
    title: str = Field(min_length=1, max_length=200)
    duration_min: int = Field(ge=1, le=600)
    video_url: str = Field(min_length=1, max_length=500)
