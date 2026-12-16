"""Playback schemas."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.domain.enums import Quality
from app.schemas.catalog import MediaCard
from app.schemas.common import OrmModel

MAX_POSITION_SEC = 60 * 60 * 24


class StartPlaybackIn(BaseModel):
    media_id: int
    episode_id: int | None = Field(default=None, description="Required for a specific episode")
    quality: Quality | None = Field(default=None, description="Wanted quality; clamped by the plan")


class AdBreakOut(BaseModel):
    at_sec: int
    length_sec: int


class PlaybackOut(BaseModel):
    view_id: int
    media_id: int
    episode_id: int | None
    title: str
    subtitle: str | None
    url: str
    quality: Quality
    available_qualities: list[Quality]
    ad_breaks: list[AdBreakOut]
    duration_sec: int
    resume_position_sec: int
    next_episode_id: int | None


class ProgressIn(BaseModel):
    position_sec: int = Field(ge=0, le=MAX_POSITION_SEC)
    watched_delta_sec: int = Field(default=0, ge=0, description="Seconds watched since last report")


class ProgressOut(BaseModel):
    completed: bool
    next_episode_id: int | None


class HistoryItem(OrmModel):
    media: MediaCard
    episode_id: int | None
    episode_title: str | None = None
    position_sec: int
    duration_sec: int
    completed: bool
    updated_at: datetime
