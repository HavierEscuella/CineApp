"""Background job that closes lapsed subscriptions and warns about ending ones."""

import logging

from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.services.container import ServiceContainer

logger = logging.getLogger(__name__)

JOB_ID = "process-subscriptions"
RUN_EVERY_MINUTES = 30


def process_subscriptions(
    session_factory: sessionmaker[Session], settings: Settings
) -> tuple[int, int]:
    """One scheduler tick; a fresh DB session per run."""
    with session_factory() as session:
        return ServiceContainer(session, settings).subscription_jobs.run()


class SubscriptionScheduler:
    def __init__(self, session_factory: sessionmaker[Session], settings: Settings) -> None:
        self._scheduler = BackgroundScheduler(timezone=settings.scheduler_timezone)
        self._scheduler.add_job(
            process_subscriptions,
            trigger="interval",
            minutes=RUN_EVERY_MINUTES,
            id=JOB_ID,
            args=[session_factory, settings],
            replace_existing=True,
        )

    def start(self) -> None:
        self._scheduler.start()
        logger.info("Subscription scheduler started")

    def stop(self) -> None:
        self._scheduler.shutdown(wait=False)
