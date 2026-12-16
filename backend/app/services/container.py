"""Composition root: wires repositories and domain objects into services for one request."""

from datetime import datetime
from functools import cached_property

from sqlalchemy.orm import Session

from app.core.config import Settings
from app.core.clients import SandboxCardProcessor
from app.core.security import TokenService
from app.core.time import utc_now
from app.domain.catalog import MediaAssembler
from app.domain.events import EventPublisher, MediaPublishedEvent, PlaybackEvent
from app.domain.notifications import NotificationService
from app.domain.payments import CardPaymentAdapter, PaymentGateway
from app.domain.plans import PlanFactoryProvider
from app.domain.recommendations import RecommendationEngine
from app.domain.streaming import build_stream_source
from app.repositories.report_repository import ViewReportRepository
from app.services.auth_service import AuthService
from app.services.catalog_service import CatalogService
from app.services.event_wiring import build_playback_publisher, build_release_publisher
from app.services.engagement_service import EngagementService
from app.services.genre_admin_service import GenreAdminService
from app.services.media_admin_service import MediaAdminService
from app.services.structure_admin_service import StructureAdminService
from app.services.inbox_service import InboxService
from app.services.notification_support import UserNotifier, build_notification_service
from app.services.history_service import HistoryService
from app.services.plan_service import PlanService
from app.services.playback_facade import PlaybackFacade
from app.services.repository_providers import RepositoryProviders
from app.services.profile_service import ProfileService
from app.services.recommendation_service import RecommendationService
from app.services.report_service import ReportService, RepositoryReportSource
from app.services.subscription_facade import SubscriptionFacade
from app.services.subscription_jobs import SubscriptionJobs
from app.services.title_detail_service import TitleDetailService
from app.services.user_admin_service import UserAdminService


def now_utc() -> datetime:
    return utc_now()


class ServiceContainer(RepositoryProviders):
    """Creates each service on first use; all of them share one DB session (DIP)."""

    def __init__(self, session: Session, settings: Settings) -> None:
        super().__init__(session)
        self._settings = settings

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
    def notification_service(self) -> NotificationService:
        return build_notification_service(self._settings, self.notifications)

    @cached_property
    def notifier(self) -> UserNotifier:
        return UserNotifier(self.users, self.notification_service)

    @cached_property
    def inbox(self) -> InboxService:
        return InboxService(self.notifications)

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
        return build_release_publisher(self.users, self.notifier, self._session.rollback)

    @cached_property
    def media_admin(self) -> MediaAdminService:
        return MediaAdminService(self.media_repo, self.genre_repo, self.release_publisher)

    @cached_property
    def structure_admin(self) -> StructureAdminService:
        return StructureAdminService(self.media_repo)

    @cached_property
    def plans(self) -> PlanService:
        return PlanService(PlanFactoryProvider(), self.subscription_repo, now_utc)

    @cached_property
    def payment_gateway(self) -> PaymentGateway:
        return CardPaymentAdapter(SandboxCardProcessor())

    @cached_property
    def subscription_facade(self) -> SubscriptionFacade:
        return SubscriptionFacade(
            self.plans,
            self.subscription_repo,
            self.payment_repo,
            self.payment_gateway,
            self.notification_service,
            now_utc,
        )

    @cached_property
    def subscription_jobs(self) -> SubscriptionJobs:
        return SubscriptionJobs(
            self.subscription_repo,
            self.users,
            self.notification_service,
            now_utc,
            self._settings.expiry_warning_days,
        )

    @cached_property
    def history(self) -> HistoryService:
        return HistoryService(self.history_repo)

    @cached_property
    def playback_publisher(self) -> EventPublisher[PlaybackEvent]:
        return build_playback_publisher(
            self.history_repo, self.view_repo, self.notifier, self._session.rollback
        )

    @cached_property
    def playback(self) -> PlaybackFacade:
        return PlaybackFacade(
            self.media_repo,
            self.history_repo,
            self.view_repo,
            self.plans,
            build_stream_source(),
            self.assembler,
            self.playback_publisher,
            now_utc,
        )

    @cached_property
    def engagement(self) -> EngagementService:
        return EngagementService(self.media_repo, self.favorite_repo, self.rating_repo)

    @cached_property
    def title_details(self) -> TitleDetailService:
        return TitleDetailService(
            self.media_repo, self.assembler, self.favorite_repo, self.rating_repo, self.history_repo
        )

    @cached_property
    def recommendations(self) -> RecommendationService:
        return RecommendationService(
            self.media_repo, self.history_repo, self.favorite_repo, RecommendationEngine()
        )

    @cached_property
    def reports(self) -> ReportService:
        source = RepositoryReportSource(ViewReportRepository(self._session), self.payment_repo)
        return ReportService(source)
