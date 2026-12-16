"""Admin: genres, films, series, seasons and episodes."""

from typing import Any

from fastapi import APIRouter, Response, status

from app.api.deps import AdminUser, Services
from app.schemas.catalog import (
    EpisodeIn,
    EpisodeOut,
    GenreIn,
    MediaDetail,
    MediaIn,
    SeasonIn,
    SeasonOut,
)
from app.schemas.common import ErrorResponse
from app.schemas.user import GenreOut

router = APIRouter(prefix="/admin", tags=["admin"])

NOT_FOUND: dict[int | str, dict[str, Any]] = {
    404: {"model": ErrorResponse, "description": "Not found"}
}
NO_CONTENT = status.HTTP_204_NO_CONTENT


@router.post("/genres", status_code=201, summary="Create a genre")
def create_genre(data: GenreIn, _admin: AdminUser, services: Services) -> GenreOut:
    return GenreOut.model_validate(services.genre_admin.create(data))


@router.put("/genres/{genre_id}", summary="Rename a genre", responses=NOT_FOUND)
def update_genre(genre_id: int, data: GenreIn, _admin: AdminUser, services: Services) -> GenreOut:
    return GenreOut.model_validate(services.genre_admin.update(genre_id, data))


@router.delete("/genres/{genre_id}", status_code=NO_CONTENT, summary="Delete a genre")
def delete_genre(genre_id: int, _admin: AdminUser, services: Services) -> Response:
    services.genre_admin.delete(genre_id)
    return Response(status_code=NO_CONTENT)


@router.post(
    "/media",
    status_code=201,
    summary="Add a film or series; viewers who like its genres get a notification",
)
def create_media(data: MediaIn, _admin: AdminUser, services: Services) -> MediaDetail:
    media = services.media_admin.create(data)
    return services.catalog.detail(media.id)


@router.put("/media/{media_id}", summary="Edit a film or series", responses=NOT_FOUND)
def update_media(
    media_id: int, data: MediaIn, _admin: AdminUser, services: Services
) -> MediaDetail:
    services.media_admin.update(media_id, data)
    return services.catalog.detail(media_id)


@router.delete("/media/{media_id}", status_code=NO_CONTENT, summary="Delete a title")
def delete_media(media_id: int, _admin: AdminUser, services: Services) -> Response:
    services.media_admin.delete(media_id)
    return Response(status_code=NO_CONTENT)


@router.post(
    "/media/{media_id}/seasons", status_code=201, summary="Add a season", responses=NOT_FOUND
)
def add_season(media_id: int, data: SeasonIn, _admin: AdminUser, services: Services) -> SeasonOut:
    return SeasonOut.model_validate(services.structure_admin.add_season(media_id, data))


@router.put("/seasons/{season_id}", summary="Edit a season", responses=NOT_FOUND)
def update_season(
    season_id: int, data: SeasonIn, _admin: AdminUser, services: Services
) -> SeasonOut:
    return SeasonOut.model_validate(services.structure_admin.update_season(season_id, data))


@router.delete("/seasons/{season_id}", status_code=NO_CONTENT, summary="Delete a season")
def delete_season(season_id: int, _admin: AdminUser, services: Services) -> Response:
    services.structure_admin.delete_season(season_id)
    return Response(status_code=NO_CONTENT)


@router.post(
    "/seasons/{season_id}/episodes", status_code=201, summary="Add an episode", responses=NOT_FOUND
)
def add_episode(
    season_id: int, data: EpisodeIn, _admin: AdminUser, services: Services
) -> EpisodeOut:
    return EpisodeOut.model_validate(services.structure_admin.add_episode(season_id, data))


@router.put("/episodes/{episode_id}", summary="Edit an episode", responses=NOT_FOUND)
def update_episode(
    episode_id: int, data: EpisodeIn, _admin: AdminUser, services: Services
) -> EpisodeOut:
    return EpisodeOut.model_validate(services.structure_admin.update_episode(episode_id, data))


@router.delete("/episodes/{episode_id}", status_code=NO_CONTENT, summary="Delete an episode")
def delete_episode(episode_id: int, _admin: AdminUser, services: Services) -> Response:
    services.structure_admin.delete_episode(episode_id)
    return Response(status_code=NO_CONTENT)
