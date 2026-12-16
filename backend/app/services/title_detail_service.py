"""A title page: the Composite tree plus what the current viewer did with it."""

from app.domain.catalog import MediaAssembler
from app.domain.errors import NotFoundError
from app.models import User
from app.repositories.catalog_repository import MediaRepository
from app.repositories.engagement_repository import FavoriteRepository, RatingRepository
from app.repositories.viewing_repository import HistoryRepository
from app.schemas.catalog import MediaDetail, ViewerState
from app.services.media_presenter import build_tree, to_detail


class TitleDetailService:
    def __init__(
        self,
        media: MediaRepository,
        assembler: MediaAssembler,
        favorites: FavoriteRepository,
        ratings: RatingRepository,
        history: HistoryRepository,
    ) -> None:
        self._media = media
        self._assembler = assembler
        self._favorites = favorites
        self._ratings = ratings
        self._history = history

    def detail(self, media_id: int, user: User | None) -> MediaDetail:
        media = self._media.get(media_id)
        if media is None:
            raise NotFoundError("Title", media_id)
        tree = build_tree(media, self._assembler)
        viewer = self._viewer_state(user, media_id) if user is not None else None
        return to_detail(media, tree, self._ratings.stats(media_id), viewer)

    def _viewer_state(self, user: User, media_id: int) -> ViewerState:
        rating = self._ratings.get(user.id, media_id)
        last = self._history.latest_for_media(user.id, media_id)
        resume = last is not None and not last.completed
        return ViewerState(
            is_favorite=self._favorites.get(user.id, media_id) is not None,
            my_rating=rating.score if rating else None,
            resume_episode_id=last.episode_id if resume and last else None,
            resume_position_sec=last.position_sec if resume and last else 0,
        )
