"""Builder (GoF) for catalog searches: CatalogQuery is built step by step and validated in build().

CatalogQueryDirector (Director) knows ready-made recipes such as "new releases".
"""

from dataclasses import dataclass, replace

from app.domain.enums import MediaKind, SortBy
from app.domain.errors import ValidationError

MIN_YEAR = 1888
MAX_YEAR = 2100
MAX_RATING = 10.0
MAX_TEXT_LENGTH = 100
NEW_RELEASE_YEARS = 2
TOP_RATED_MIN_RATING = 7.5


@dataclass(frozen=True)
class CatalogQuery:
    """Product: an immutable, already validated search request."""

    text: str | None = None
    kind: MediaKind | None = None
    genre_id: int | None = None
    year_from: int | None = None
    year_to: int | None = None
    country: str | None = None
    min_rating: float | None = None
    premium_only: bool | None = None
    sort: SortBy = SortBy.NEWEST


class CatalogQueryBuilder:
    """Builder: every step returns the builder, build() checks the whole combination."""

    def __init__(self) -> None:
        self._query = CatalogQuery()

    def with_text(self, text: str | None) -> "CatalogQueryBuilder":
        cleaned = text.strip() if text else None
        self._query = replace(self._query, text=cleaned or None)
        return self

    def with_kind(self, kind: MediaKind | None) -> "CatalogQueryBuilder":
        self._query = replace(self._query, kind=kind)
        return self

    def with_genre(self, genre_id: int | None) -> "CatalogQueryBuilder":
        self._query = replace(self._query, genre_id=genre_id)
        return self

    def with_years(self, year_from: int | None, year_to: int | None) -> "CatalogQueryBuilder":
        self._query = replace(self._query, year_from=year_from, year_to=year_to)
        return self

    def with_country(self, country: str | None) -> "CatalogQueryBuilder":
        self._query = replace(self._query, country=country.strip() if country else None)
        return self

    def with_min_rating(self, min_rating: float | None) -> "CatalogQueryBuilder":
        self._query = replace(self._query, min_rating=min_rating)
        return self

    def with_premium_only(self, premium_only: bool | None) -> "CatalogQueryBuilder":
        self._query = replace(self._query, premium_only=premium_only)
        return self

    def sorted_by(self, sort: SortBy) -> "CatalogQueryBuilder":
        self._query = replace(self._query, sort=sort)
        return self

    def build(self) -> CatalogQuery:
        query = self._query
        self._check_years(query)
        if query.min_rating is not None and not 0 <= query.min_rating <= MAX_RATING:
            raise ValidationError(f"min_rating must be between 0 and {MAX_RATING:g}")
        if query.text is not None and len(query.text) > MAX_TEXT_LENGTH:
            raise ValidationError(f"Search text is longer than {MAX_TEXT_LENGTH} characters")
        return query

    @staticmethod
    def _check_years(query: CatalogQuery) -> None:
        for year in (query.year_from, query.year_to):
            if year is not None and not MIN_YEAR <= year <= MAX_YEAR:
                raise ValidationError(f"Year must be between {MIN_YEAR} and {MAX_YEAR}")
        if query.year_from and query.year_to and query.year_from > query.year_to:
            raise ValidationError("year_from must not be greater than year_to")


class CatalogQueryDirector:
    """Director: ready-made search recipes assembled with a builder."""

    def __init__(self, builder: CatalogQueryBuilder) -> None:
        self._builder = builder

    def new_releases(self, current_year: int) -> CatalogQuery:
        return (
            self._builder.with_years(current_year - NEW_RELEASE_YEARS, current_year)
            .sorted_by(SortBy.NEWEST)
            .build()
        )

    def top_rated(self) -> CatalogQuery:
        return self._builder.with_min_rating(TOP_RATED_MIN_RATING).sorted_by(SortBy.RATING).build()

    def trending(self) -> CatalogQuery:
        return self._builder.sorted_by(SortBy.POPULAR).build()
