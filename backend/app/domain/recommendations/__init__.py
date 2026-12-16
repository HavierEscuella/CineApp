"""Recommendations: Strategy pattern (scoring) with an engine as its context."""

from app.domain.recommendations.engine import Recommendation, RecommendationEngine
from app.domain.recommendations.strategies import (
    Candidate,
    FavoriteGenresStrategy,
    PopularityStrategy,
    RecommendationStrategy,
    UserTaste,
    WatchedGenresStrategy,
)

__all__ = [
    "Candidate",
    "FavoriteGenresStrategy",
    "PopularityStrategy",
    "Recommendation",
    "RecommendationEngine",
    "RecommendationStrategy",
    "UserTaste",
    "WatchedGenresStrategy",
]
