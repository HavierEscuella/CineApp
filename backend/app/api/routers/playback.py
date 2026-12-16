"""Playback: start a stream, report progress, watch history."""

from typing import Any

from fastapi import APIRouter, Response, status

from app.api.deps import CurrentUser, Services
from app.schemas.common import ErrorResponse
from app.schemas.playback import (
    HistoryItem,
    PlaybackOut,
    ProgressIn,
    ProgressOut,
    StartPlaybackIn,
)

router = APIRouter(tags=["playback"])

NOT_FOUND: dict[int | str, dict[str, Any]] = {
    404: {"model": ErrorResponse, "description": "Not found or not yours"}
}


@router.post(
    "/playback/start",
    status_code=status.HTTP_201_CREATED,
    summary="Start watching: stream URL, quality, ad breaks and resume position",
    responses={
        **NOT_FOUND,
        403: {"model": ErrorResponse, "description": "Premium title and no Premium plan"},
    },
)
def start_playback(data: StartPlaybackIn, user: CurrentUser, services: Services) -> PlaybackOut:
    return services.playback.start(user, data.media_id, data.episode_id, data.quality)


@router.post(
    "/playback/{view_id}/progress",
    summary="Report the position; saves the resume point and notifies the Observer listeners",
    responses=NOT_FOUND,
)
def report_progress(
    view_id: int, data: ProgressIn, user: CurrentUser, services: Services
) -> ProgressOut:
    return services.playback.progress(user, view_id, data)


@router.get("/me/history", summary="Continue watching: my newest resume point of each title")
def my_history(user: CurrentUser, services: Services) -> list[HistoryItem]:
    return services.history.recent(user)


@router.delete(
    "/me/history/{media_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Remove a title from my history",
)
def clear_history(media_id: int, user: CurrentUser, services: Services) -> Response:
    services.history.clear_title(user, media_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
