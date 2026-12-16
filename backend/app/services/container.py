"""Composition root: wires repositories and domain objects into services for one request."""

from functools import cached_property

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.security import TokenService
from app.domain.catalog import MediaAssembler
from app.domain.events import EventPublisher, MediaPublishedEvent, NewReleaseListener
from app.domain.notifications import NotificationService
from app.repositories.catalog_repository import GenreRepository, MediaRepository
from app.repositories.notification_repository import NotificationRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
from app.services.catalog_service import CatalogService
from app.services.genre_admin_service import GenreAdminService
from app.services.listener_support import TransactionalListener
from app.services.media_admin_service import MediaAdminService
from app.services.structure_admin_service import StructureAdminService
from app.services.inbox_service import InboxService
from app.services.notification_support import UserNotifier, build_notification_service
from app.services.profile_service import ProfileService
from app.services.user_admin_service import UserAdminService


class ServiceContainer:
    """Creates each service on first use; all of them share one DB session (DIP)."""

    def __init__(self, session: Session, settings: Settings) -> None:
        self._session = session
        self._settings = settings

    @cached_property
    def users(self) -> UserRepository:
        return UserRepository(self._session)

    @cached_property
    def auth(self) -> AuthService:
        return AuthService(self.users, TokenService(self._settings))

    @cached_property
    def profiles(self) -> ProfileService:
        return ProfileService(self.users)

    @cached_property
    def user_admin(self) -> UserAdminService:
        return UserAdminService(self.users)

    @cached_property
    def notifications(self) -> NotificationRepository:
        return NotificationRepository(self._session)

    @cached_property
    def notification_service(self) -> NotificationService:
        return build_notification_service(self._settings, self.notifications)

    @cached_property
    def notifier(self) -> UserNotifier:
        return UserNotifier(self.users, self.notification_service)

    @cached_property
    def inbox(self) -> InboxService:
        return InboxService(self.notifications)

    @cached_property
    def genre_repo(self) -> GenreRepository:
        return GenreRepository(self._session)

    @cached_property
    def media_repo(self) -> MediaRepository:
        return MediaRepository(self._session)

    @cached_property
    def assembler(self) -> MediaAssembler:
        return MediaAssembler()

    @cached_property
    def catalog(self) -> CatalogService:
        return CatalogService(self.genre_repo, self.media_repo, self.assembler)

    @cached_property
    def genre_admin(self) -> GenreAdminService:
        return GenreAdminService(self.genre_repo)

    @cached_property
    def release_publisher(self) -> EventPublisher[MediaPublishedEvent]:
        """Observers of MediaPublishedEvent; a new reaction is one more subscribe() line."""
        publisher: EventPublisher[MediaPublishedEvent] = EventPublisher()
        listener = NewReleaseListener(self.users, self.notifier)
        publisher.subscribe(TransactionalListener(listener, self._session.rollback))
        return publisher

    @cached_property
    def media_admin(self) -> MediaAdminService:
        return MediaAdminService(self.media_repo, self.genre_repo, self.release_publisher)

    @cached_property
    def structure_admin(self) -> StructureAdminService:
        return StructureAdminService(self.media_repo)
