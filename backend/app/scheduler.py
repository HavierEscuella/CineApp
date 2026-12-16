"""Background job that sends due workout reminders every minute."""

import logging
from datetime import datetime
from zoneinfo import ZoneInfo

from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings
from app.services.container import ServiceContainer

logger = logging.getLogger(__name__)

JOB_ID = "send-due-reminders"


def send_due_reminders(session_factory: sessionmaker[Session], settings: Settings) -> int:
    """One scheduler tick: reminders are stored in the users' local time zone."""
    local_now = datetime.now(ZoneInfo(settings.reminder_timezone)).replace(tzinfo=None)
    with session_factory() as session:
        return ServiceContainer(session, settings).reminders.send_due(local_now)


class ReminderScheduler:
    def __init__(self, session_factory: sessionmaker[Session], settings: Settings) -> None:
        self._scheduler = BackgroundScheduler(timezone=settings.reminder_timezone)
        self._scheduler.add_job(
            send_due_reminders,
            trigger="cron",
            minute="*",
            id=JOB_ID,
            args=[session_factory, settings],
            replace_existing=True,
        )

    def start(self) -> None:
        self._scheduler.start()
        logger.info("Reminder scheduler started")

    def stop(self) -> None:
        self._scheduler.shutdown(wait=False)
