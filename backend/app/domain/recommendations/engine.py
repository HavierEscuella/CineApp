"""RecommendationEngine: Strategy context. Picks a strategy for the viewer and ranks titles."""

from dataclasses import dataclass

from app.domain.recommendations.strategies import (
    Candidate,
    FavoriteGenresStrategy,
    PopularityStrategy,
    RecommendationStrategy,
    UserTaste,
    WatchedGenresStrategy,
)

DEFAULT_LIMIT = 12


@dataclass(frozen=True)
class Recommendation:
    media_id: int
    score: float
    strategy: str


class RecommendationEngine:
    """Strategy: Context. Strategies are injected, the engine never creates them (DIP)."""

    def __init__(
        self,
        watched: RecommendationStrategy | None = None,
        favorites: RecommendationStrategy | None = None,
        popular: RecommendationStrategy | None = None,
    ) -> None:
        self._watched = watched or WatchedGenresStrategy()
        self._favorites = favorites or FavoriteGenresStrategy()
        self._popular = popular or PopularityStrategy()

    def select_strategy(self, taste: UserTaste) -> RecommendationStrategy:
        if taste.has_history:
            return self._watched
        if taste.has_preferences:
            return self._favorites
        return self._popular

    def recommend(
        self, candidates: list[Candidate], taste: UserTaste, limit: int = DEFAULT_LIMIT
    ) -> list[Recommendation]:
        strategy = self.select_strategy(taste)
        fresh = [item for item in candidates if item.media_id not in taste.watched_media_ids]
        ranked = sorted(
            (
                Recommendation(item.media_id, strategy.score(item, taste), strategy.name)
                for item in fresh
            ),
            key=lambda item: (-item.score, item.media_id),
        )
        return ranked[:limit]
