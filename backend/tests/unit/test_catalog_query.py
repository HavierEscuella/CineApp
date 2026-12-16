"""Builder and Director tests for catalog searches."""

import pytest

from app.domain.catalog import CatalogQueryBuilder, CatalogQueryDirector
from app.domain.enums import MediaKind, SortBy
from app.domain.errors import ValidationError


def test_builder_collects_all_steps() -> None:
    query = (
        CatalogQueryBuilder()
        .with_text("  matrix ")
        .with_kind(MediaKind.FILM)
        .with_genre(3)
        .with_years(1990, 2005)
        .with_country("USA")
        .with_min_rating(7)
        .with_premium_only(False)
        .sorted_by(SortBy.RATING)
        .build()
    )

    assert query.text == "matrix"
    assert (query.kind, query.genre_id, query.year_from, query.year_to) == (
        MediaKind.FILM,
        3,
        1990,
        2005,
    )
    assert query.sort == SortBy.RATING


def test_blank_text_becomes_none() -> None:
    assert CatalogQueryBuilder().with_text("   ").build().text is None


@pytest.mark.parametrize(
    "configure",
    [
        lambda b: b.with_years(2010, 2000),
        lambda b: b.with_years(1500, None),
        lambda b: b.with_min_rating(11),
        lambda b: b.with_text("x" * 101),
    ],
)
def test_build_rejects_invalid_combinations(configure) -> None:  # type: ignore[no-untyped-def]
    builder = CatalogQueryBuilder()
    configure(builder)

    with pytest.raises(ValidationError):
        builder.build()


def test_director_recipes() -> None:
    new = CatalogQueryDirector(CatalogQueryBuilder()).new_releases(2025)
    top = CatalogQueryDirector(CatalogQueryBuilder()).top_rated()
    trending = CatalogQueryDirector(CatalogQueryBuilder()).trending()

    assert (new.year_from, new.year_to, new.sort) == (2023, 2025, SortBy.NEWEST)
    assert top.min_rating == 7.5 and top.sort == SortBy.RATING
    assert trending.sort == SortBy.POPULAR
