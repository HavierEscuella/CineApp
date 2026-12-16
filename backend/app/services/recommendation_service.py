"""Builds candidates and the viewer's taste from the database and asks the Strategy engine."""

from app.domain.recommendations import Candidate, RecommendationEngine, UserTaste
from app.models import Media, User
from app.repositories.catalog_repository import MediaRepository
from app.repositories.engagement_repository import FavoriteRepository
from app.repositories.viewing_repository import HistoryRepository
from app.schemas.engagement import RecommendationOut
from app.schemas.catalog import MediaCard


def to_candidate(media: Media) -> Candidate:
    return Candidate(
        media_id=media.id,
        genre_ids=frozenset(genre.id for genre in media.genres),
        rating=media.rating,
        popularity=media.view_count,
        year=media.year,
    )


class RecommendationService:
    def __init__(
        self,
        media: MediaRepository,
        history: HistoryRepository,
        favorites: FavoriteRepository,
        engine: RecommendationEngine,
    ) -> None:
        self._media = media
        self._history = history
        self._favorites = favorites
        self._engine = engine

    def recommend(self, user: User | None, limit: int) -> list[RecommendationOut]:
        titles = {media.id: media for media in self._media.list_all()}
        candidates = [to_candidate(media) for media in titles.values()]
        picked = self._engine.recommend(candidates, self._taste(user), limit)
        return [
            RecommendationOut(
                media=MediaCard.model_validate(titles[item.media_id]),
                score=round(item.score, 3),
                strategy=item.strategy,
            )
            for item in picked
        ]

    def _taste(self, user: User | None) -> UserTaste:
        if user is None:
            return UserTaste()
        chosen = {genre.id for genre in user.profile.favorite_genres} if user.profile else set()
        return UserTaste(
            genre_weights=self._history.genre_weights(user.id),
            favorite_genre_ids=frozenset(chosen | self._favorites.genre_ids(user.id)),
            watched_media_ids=frozenset(self._history.watched_media_ids(user.id)),
        )
