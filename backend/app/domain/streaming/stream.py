"""Data passed through the streaming chain."""

from dataclasses import dataclass, field

from app.domain.catalog import Media, Playable
from app.domain.enums import Quality
from app.domain.plans import AdBreak, Plan


@dataclass(frozen=True)
class StreamRequest:
    media: Media
    playable: Playable
    plan: Plan
    source_max_quality: Quality
    quality: Quality | None = None


@dataclass(frozen=True)
class Stream:
    url: str
    quality: Quality
    available_qualities: list[Quality]
    duration_min: int
    ad_breaks: list[AdBreak] = field(default_factory=list)
