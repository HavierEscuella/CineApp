"""Repository providers: one cached repository per table group, all on one DB session."""

from functools import cached_property

from sqlalchemy.orm import Session

from app.repositories.catalog_repository import GenreRepository, MediaRepository
from app.repositories.engagement_repository import FavoriteRepository, RatingRepository
from app.repositories.notification_repository import NotificationRepository
from app.repositories.subscription_repository import PaymentRepository, SubscriptionRepository
from app.repositories.user_repository import UserRepository
from app.repositories.viewing_repository import HistoryRepository, ViewLogRepository


class RepositoryProviders:
    def __init__(self, session: Session) -> None:
        self._session = session

    @cached_property
    def users(self) -> UserRepository:
        return UserRepository(self._session)

    @cached_property
    def notifications(self) -> NotificationRepository:
        return NotificationRepository(self._session)

    @cached_property
    def genre_repo(self) -> GenreRepository:
        return GenreRepository(self._session)

    @cached_property
    def media_repo(self) -> MediaRepository:
        return MediaRepository(self._session)

    @cached_property
    def subscription_repo(self) -> SubscriptionRepository:
        return SubscriptionRepository(self._session)

    @cached_property
    def payment_repo(self) -> PaymentRepository:
        return PaymentRepository(self._session)

    @cached_property
    def history_repo(self) -> HistoryRepository:
        return HistoryRepository(self._session)

    @cached_property
    def view_repo(self) -> ViewLogRepository:
        return ViewLogRepository(self._session)

    @cached_property
    def favorite_repo(self) -> FavoriteRepository:
        return FavoriteRepository(self._session)

    @cached_property
    def rating_repo(self) -> RatingRepository:
        return RatingRepository(self._session)
