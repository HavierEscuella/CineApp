"""Public catalog use cases: search with filters, title details, filter options."""

from app.domain.catalog import CatalogQueryBuilder, MediaAssembler
from app.domain.enums import MediaKind, SortBy
from app.domain.errors import NotFoundError
from app.repositories.catalog_repository import GenreRepository, MediaRepository
from app.schemas.catalog import CatalogFilters, MediaCard, MediaDetail
from app.schemas.common import Page
from app.schemas.user import GenreOut
from app.services.media_presenter import build_tree, to_card, to_detail
from dataclasses import dataclass


@dataclass(frozen=True)
class SearchParams:
    text: str | None = None
    kind: MediaKind | None = None
    genre_id: int | None = None
    year_from: int | None = None
    year_to: int | None = None
    country: str | None = None
    min_rating: float | None = None
    premium_only: bool | None = None
    sort: SortBy = SortBy.NEWEST


class CatalogService:
    def __init__(
        self, genres: GenreRepository, media: MediaRepository, assembler: MediaAssembler
    ) -> None:
        self._genres = genres
        self._media = media
        self._assembler = assembler

    def search(self, params: SearchParams, limit: int, offset: int) -> Page[MediaCard]:
        query = (
            CatalogQueryBuilder()
            .with_text(params.text)
            .with_kind(params.kind)
            .with_genre(params.genre_id)
            .with_years(params.year_from, params.year_to)
            .with_country(params.country)
            .with_min_rating(params.min_rating)
            .with_premium_only(params.premium_only)
            .sorted_by(params.sort)
            .build()
        )
        items, total = self._media.search(query, limit, offset)
        return Page(items=[to_card(item) for item in items], total=total)

    def detail(self, media_id: int) -> MediaDetail:
        media = self._media.get(media_id)
        if media is None:
            raise NotFoundError("Title", media_id)
        return to_detail(media, build_tree(media, self._assembler))

    def genres(self) -> list[GenreOut]:
        return [GenreOut.model_validate(genre) for genre in self._genres.list_all()]

    def filters(self) -> CatalogFilters:
        bounds = self._media.year_bounds()
        return CatalogFilters(
            genres=self.genres(),
            countries=self._media.countries(),
            min_year=bounds[0] if bounds else None,
            max_year=bounds[1] if bounds else None,
        )
