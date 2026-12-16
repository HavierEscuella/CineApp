"""Public catalog: genres, filters, search and title details."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.deps import OptionalUser, Services
from app.domain.enums import MediaKind, SortBy
from app.schemas.catalog import CatalogFilters, MediaCard, MediaDetail
from app.schemas.common import ErrorResponse, Page, PageParams
from app.schemas.user import GenreOut
from app.services.catalog_service import SearchParams

router = APIRouter(tags=["catalog"])


def search_params(
    q: Annotated[str | None, Query(description="Search in title and description")] = None,
    kind: MediaKind | None = None,
    genre_id: int | None = None,
    year_from: int | None = None,
    year_to: int | None = None,
    country: str | None = None,
    min_rating: float | None = None,
    premium: Annotated[bool | None, Query(description="true = only Premium titles")] = None,
    sort: SortBy = SortBy.NEWEST,
) -> SearchParams:
    return SearchParams(q, kind, genre_id, year_from, year_to, country, min_rating, premium, sort)


@router.get("/genres", summary="All genres")
def list_genres(services: Services) -> list[GenreOut]:
    return services.catalog.genres()


@router.get("/catalog/filters", summary="Values for the catalog filters")
def catalog_filters(services: Services) -> CatalogFilters:
    return services.catalog.filters()


@router.get(
    "/media",
    summary="Search films and series (text, kind, genre, year, country, rating, sort)",
    responses={422: {"model": ErrorResponse, "description": "Invalid filter combination"}},
)
def search_media(
    services: Services,
    params: Annotated[SearchParams, Depends(search_params)],
    page: Annotated[PageParams, Depends()],
) -> Page[MediaCard]:
    return services.catalog.search(params, page.limit, page.offset)


@router.get(
    "/media/{media_id}",
    summary="A film or series with seasons, episodes, duration and (if signed in) my state",
    responses={404: {"model": ErrorResponse, "description": "Title not found"}},
)
def get_media(media_id: int, user: OptionalUser, services: Services) -> MediaDetail:
    return services.title_details.detail(media_id, user)
