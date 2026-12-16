"""Favourites and ratings of the signed-in viewer."""

from app.domain.errors import NotFoundError
from app.models import Favorite, Rating, User
from app.repositories.catalog_repository import MediaRepository
from app.repositories.engagement_repository import FavoriteRepository, RatingRepository
from app.schemas.catalog import MediaCard


class EngagementService:
    def __init__(
        self, media: MediaRepository, favorites: FavoriteRepository, ratings: RatingRepository
    ) -> None:
        self._media = media
        self._favorites = favorites
        self._ratings = ratings

    def list_favorites(self, user: User) -> list[MediaCard]:
        return [MediaCard.model_validate(item) for item in self._favorites.list_media(user.id)]

    def add_favorite(self, user: User, media_id: int) -> None:
        self._require_title(media_id)
        if self._favorites.get(user.id, media_id) is None:
            self._favorites.add(Favorite(user_id=user.id, media_id=media_id))
            self._favorites.commit()

    def remove_favorite(self, user: User, media_id: int) -> None:
        favorite = self._favorites.get(user.id, media_id)
        if favorite is not None:
            self._favorites.delete(favorite)
            self._favorites.commit()

    def rate(self, user: User, media_id: int, score: int) -> tuple[float | None, int]:
        self._require_title(media_id)
        rating = self._ratings.get(user.id, media_id)
        if rating is None:
            self._ratings.add(Rating(user_id=user.id, media_id=media_id, score=score))
        else:
            rating.score = score
        self._ratings.commit()
        return self._ratings.stats(media_id)

    def remove_rating(self, user: User, media_id: int) -> tuple[float | None, int]:
        rating = self._ratings.get(user.id, media_id)
        if rating is not None:
            self._ratings.delete(rating)
            self._ratings.commit()
        return self._ratings.stats(media_id)

    def _require_title(self, media_id: int) -> None:
        if self._media.get(media_id) is None:
            raise NotFoundError("Title", media_id)
