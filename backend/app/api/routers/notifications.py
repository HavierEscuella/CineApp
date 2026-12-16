"""In-app notifications."""

from typing import Annotated, Any

from fastapi import APIRouter, Depends

from app.api.deps import CurrentUser, Services
from app.schemas.common import ErrorResponse, PageParams
from app.schemas.notification import NotificationOut, NotificationPage

router = APIRouter(prefix="/notifications", tags=["notifications"])

NOT_FOUND: dict[int | str, dict[str, Any]] = {
    404: {"model": ErrorResponse, "description": "Not found or not yours"}
}


@router.get("", summary="My notifications with the unread counter")
def list_notifications(
    user: CurrentUser, services: Services, page: Annotated[PageParams, Depends()]
) -> NotificationPage:
    return services.inbox.page(user, page.limit, page.offset)


@router.patch("/read-all", summary="Mark all my notifications as read")
def mark_all_read(user: CurrentUser, services: Services) -> dict[str, int]:
    return {"updated": services.inbox.mark_all_read(user)}


@router.patch("/{notification_id}/read", summary="Mark a notification as read", responses=NOT_FOUND)
def mark_read(notification_id: int, user: CurrentUser, services: Services) -> NotificationOut:
    return NotificationOut.model_validate(services.inbox.mark_read(user, notification_id))
