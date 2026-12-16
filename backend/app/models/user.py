"""User accounts and viewer profiles."""

from datetime import date, datetime

from sqlalchemy import Column, Date, DateTime, ForeignKey, String, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.time import utc_now
from app.domain.enums import Quality, Role
from app.models.catalog import Genre
from app.models.types import enum_type

profile_genres = Table(
    "profile_genres",
    Base.metadata,
    Column("profile_id", ForeignKey("user_profiles.id", ondelete="CASCADE"), primary_key=True),
    Column("genre_id", ForeignKey("genres.id", ondelete="CASCADE"), primary_key=True),
)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    display_name: Mapped[str] = mapped_column(String(100))
    role: Mapped[Role] = mapped_column(enum_type(Role), default=Role.USER)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utc_now)

    profile: Mapped["UserProfile | None"] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), unique=True)
    avatar_url: Mapped[str | None] = mapped_column(String(500), default=None)
    country: Mapped[str | None] = mapped_column(String(80), default=None)
    birth_date: Mapped[date | None] = mapped_column(Date, default=None)
    preferred_quality: Mapped[Quality | None] = mapped_column(enum_type(Quality), default=None)

    user: Mapped[User] = relationship(back_populates="profile")
    favorite_genres: Mapped[list[Genre]] = relationship(secondary=profile_genres)
