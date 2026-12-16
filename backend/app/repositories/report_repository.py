"""Queries that feed the reports."""

from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models import Media, ViewLog
from app.repositories.base import Repository


class ViewReportRepository(Repository):
    def views_between(self, start: datetime, end: datetime) -> list[ViewLog]:
        query = (
            select(ViewLog)
            .where(ViewLog.started_at >= start, ViewLog.started_at < end)
            .options(selectinload(ViewLog.media).selectinload(Media.genres))
            .order_by(ViewLog.started_at)
        )
        return list(self._session.scalars(query))
