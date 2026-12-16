"""Strategy (GoF): three ways to score a title for a user.

RecommendationStrategy is the interface; every concrete strategy is a separate class, so a
new recommendation idea never changes the existing ones (Open/Closed).
"""

from dataclasses import dataclass, field
from typing import Protocol

MAX_RATING = 10.0


@dataclass(frozen=True)
class Candidate:
    media_id: int
    genre_ids: frozenset[int]
    rating: float
    popularity: int
    year: int


@dataclass(frozen=True)
class UserTaste:
    """What the system knows about a viewer; all fields come from the database."""

    genre_weights: dict[int, float] = field(default_factory=dict)
    favorite_genre_ids: frozenset[int] = frozenset()
    watched_media_ids: frozenset[int] = frozenset()

    @property
    def has_history(self) -> bool:
        return bool(self.genre_weights)

    @property
    def has_preferences(self) -> bool:
        return bool(self.favorite_genre_ids)


class RecommendationStrategy(Protocol):
    """Strategy: interface."""

    name: str

    def score(self, candidate: Candidate, taste: UserTaste) -> float: ...


class WatchedGenresStrategy:
    """Strategy: ConcreteStrategy. Genres the user actually watched count the most."""

    name = "watched-genres"

    def score(self, candidate: Candidate, taste: UserTaste) -> float:
        total = sum(taste.genre_weights.values()) or 1.0
        affinity = sum(taste.genre_weights.get(genre, 0.0) for genre in candidate.genre_ids)
        return affinity / total + candidate.rating / MAX_RATING * 0.1


class FavoriteGenresStrategy:
    """Strategy: ConcreteStrategy. For new users: genres picked in the profile or favorited."""

    name = "favorite-genres"

    def score(self, candidate: Candidate, taste: UserTaste) -> float:
        shared = len(candidate.genre_ids & taste.favorite_genre_ids)
        share = shared / max(len(taste.favorite_genre_ids), 1)
        return share + candidate.rating / MAX_RATING * 0.1


class PopularityStrategy:
    """Strategy: ConcreteStrategy. Cold start: the best rated and most watched titles."""

    name = "popular"

    def score(self, candidate: Candidate, taste: UserTaste) -> float:
        return candidate.rating / MAX_RATING + candidate.popularity / (candidate.popularity + 50)
