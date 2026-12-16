"""Notification schemas."""

from datetime import datetime

from pydantic import BaseModel

from app.schemas.common import OrmModel


class NotificationOut(OrmModel):
    id: int
    message: str
    is_read: bool
    created_at: datetime


class NotificationPage(BaseModel):
    items: list[NotificationOut]
    total: int
    unread: int
