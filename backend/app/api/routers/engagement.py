"""Favourites, ratings and recommendations."""

from typing import Annotated, Any

from fastapi import APIRouter, Query, Response, status

from app.api.deps import CurrentUser, OptionalUser, Services
from app.schemas.catalog import MediaCard
from app.schemas.common import ErrorResponse
from app.schemas.engagement import RatingIn, RatingOut, RecommendationOut

router = APIRouter(tags=["engagement"])

NOT_FOUND: dict[int | str, dict[str, Any]] = {
    404: {"model": ErrorResponse, "description": "Title not found"}
}
NO_CONTENT = status.HTTP_204_NO_CONTENT


@router.get("/me/favorites", summary="My favourite titles")
def list_favorites(user: CurrentUser, services: Services) -> list[MediaCard]:
    return services.engagement.list_favorites(user)


@router.put(
    "/me/favorites/{media_id}",
    status_code=NO_CONTENT,
    summary="Add to favourites",
    responses=NOT_FOUND,
)
def add_favorite(media_id: int, user: CurrentUser, services: Services) -> Response:
    services.engagement.add_favorite(user, media_id)
    return Response(status_code=NO_CONTENT)


@router.delete("/me/favorites/{media_id}", status_code=NO_CONTENT, summary="Remove from favourites")
def remove_favorite(media_id: int, user: CurrentUser, services: Services) -> Response:
    services.engagement.remove_favorite(user, media_id)
    return Response(status_code=NO_CONTENT)


@router.put("/media/{media_id}/rating", summary="Rate a title from 1 to 10", responses=NOT_FOUND)
def rate(media_id: int, data: RatingIn, user: CurrentUser, services: Services) -> RatingOut:
    average, votes = services.engagement.rate(user, media_id, data.score)
    return RatingOut(my_rating=data.score, user_rating=average, votes=votes)


@router.delete("/media/{media_id}/rating", summary="Remove my rating")
def remove_rating(media_id: int, user: CurrentUser, services: Services) -> RatingOut:
    average, votes = services.engagement.remove_rating(user, media_id)
    return RatingOut(my_rating=None, user_rating=average, votes=votes)


@router.get(
    "/recommendations",
    summary="Recommended titles (Strategy: watched genres, favourite genres or popularity)",
)
def recommendations(
    user: OptionalUser,
    services: Services,
    limit: Annotated[int, Query(ge=1, le=50)] = 12,
) -> list[RecommendationOut]:
    return services.recommendations.recommend(user, limit)
