"""Enumerations shared by the domain, ORM models and API schemas."""

from enum import StrEnum


class Role(StrEnum):
    USER = "USER"
    ADMIN = "ADMIN"


class MediaKind(StrEnum):
    FILM = "FILM"
    SERIES = "SERIES"


class PlanType(StrEnum):
    FREE = "FREE"
    PREMIUM = "PREMIUM"


class SubscriptionStatus(StrEnum):
    ACTIVE = "ACTIVE"
    CANCELLED = "CANCELLED"  # no renewal, access lasts until expires_at
    EXPIRED = "EXPIRED"


class PaymentStatus(StrEnum):
    PAID = "PAID"
    FAILED = "FAILED"


class Quality(StrEnum):
    P480 = "480p"
    P720 = "720p"
    P1080 = "1080p"
    P2160 = "2160p"

    @property
    def height(self) -> int:
        return int(self.value.removesuffix("p"))


class SortBy(StrEnum):
    NEWEST = "NEWEST"
    RATING = "RATING"
    POPULAR = "POPULAR"
    TITLE = "TITLE"


class ChannelType(StrEnum):
    EMAIL = "EMAIL"
    PUSH = "PUSH"
    IN_APP = "IN_APP"
