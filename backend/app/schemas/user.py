"""User and profile schemas."""

from datetime import date, datetime

from pydantic import BaseModel, Field, field_validator

from app.domain.enums import Quality, Role
from app.schemas.common import OrmModel

MAX_AGE_YEARS = 120
MAX_FAVORITE_GENRES = 10


class GenreOut(OrmModel):
    id: int
    name: str


class ProfileIn(BaseModel):
    avatar_url: str | None = Field(default=None, max_length=500)
    country: str | None = Field(default=None, max_length=80)
    birth_date: date | None = None
    preferred_quality: Quality | None = None
    favorite_genre_ids: list[int] = Field(default_factory=list, max_length=MAX_FAVORITE_GENRES)

    @field_validator("birth_date")
    @classmethod
    def check_birth_date(cls, birth_date: date | None) -> date | None:
        if birth_date is None:
            return None
        years = (date.today() - birth_date).days / 365.25
        if not 0 <= years <= MAX_AGE_YEARS:
            raise ValueError("birth date is not realistic")
        return birth_date


class ProfileOut(OrmModel):
    avatar_url: str | None
    country: str | None
    birth_date: date | None
    preferred_quality: Quality | None
    favorite_genres: list[GenreOut]


class UserOut(OrmModel):
    id: int
    email: str
    display_name: str
    role: Role
    created_at: datetime


class MeOut(UserOut):
    profile: ProfileOut | None


class RoleUpdate(BaseModel):
    role: Role
