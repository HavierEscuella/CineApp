"""Composition root: wires repositories and domain objects into services for one request."""

from functools import cached_property

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.security import TokenService
from app.domain.notifications import NotificationService
from app.repositories.notification_repository import NotificationRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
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
