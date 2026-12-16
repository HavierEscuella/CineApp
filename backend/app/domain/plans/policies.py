"""Policies produced by the plan factories: what quality and how many ads a plan gets."""

from dataclasses import dataclass
from typing import Protocol

from app.domain.enums import Quality

QUALITY_ORDER = [Quality.P480, Quality.P720, Quality.P1080, Quality.P2160]
SECONDS_IN_MINUTE = 60


def qualities_up_to(maximum: Quality) -> list[Quality]:
    return [quality for quality in QUALITY_ORDER if quality.height <= maximum.height]


@dataclass(frozen=True)
class AdBreak:
    at_sec: int
    length_sec: int


class QualityPolicy(Protocol):
    """Abstract Factory: abstract product A."""

    @property
    def max_quality(self) -> Quality: ...

    def choose(self, requested: Quality | None, available: list[Quality]) -> Quality:
        """The best quality that the plan allows, the file has and the user asked for."""
        ...


class AdPolicy(Protocol):
    """Abstract Factory: abstract product B."""

    def ad_breaks(self, duration_min: int) -> list[AdBreak]: ...


@dataclass(frozen=True)
class CappedQualityPolicy:
    """Abstract Factory: concrete product A. Never goes above `max_quality`."""

    max_quality: Quality

    def choose(self, requested: Quality | None, available: list[Quality]) -> Quality:
        allowed = [item for item in available if item.height <= self.max_quality.height]
        if not allowed:
            return min(available, key=lambda item: item.height)
        wanted = requested or max(allowed, key=lambda item: item.height)
        fitting = [item for item in allowed if item.height <= wanted.height]
        return max(fitting or allowed, key=lambda item: item.height)


@dataclass(frozen=True)
class PeriodicAdPolicy:
    """Abstract Factory: concrete product B. A break every `interval_min` minutes."""

    interval_min: int
    break_length_sec: int

    def ad_breaks(self, duration_min: int) -> list[AdBreak]:
        breaks = [
            AdBreak(at_sec=minute * SECONDS_IN_MINUTE, length_sec=self.break_length_sec)
            for minute in range(self.interval_min, duration_min, self.interval_min)
        ]
        return [AdBreak(0, self.break_length_sec), *breaks]


class NoAdPolicy:
    """Abstract Factory: concrete product B for paying users."""

    def ad_breaks(self, duration_min: int) -> list[AdBreak]:
        return []
