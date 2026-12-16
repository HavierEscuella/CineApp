"""Catalog domain: Composite media tree, its assembler, and the search Builder/Director."""

from app.domain.catalog.assembler import (
    EpisodeRecord,
    MediaAssembler,
    MediaRecord,
    SeasonRecord,
)
from app.domain.catalog.components import Media, MediaComponent, Playable, Season
from app.domain.catalog.query import (
    CatalogQuery,
    CatalogQueryBuilder,
    CatalogQueryDirector,
    MAX_YEAR,
    MIN_YEAR,
)

__all__ = [
    "CatalogQuery",
    "CatalogQueryBuilder",
    "CatalogQueryDirector",
    "EpisodeRecord",
    "MAX_YEAR",
    "MIN_YEAR",
    "Media",
    "MediaAssembler",
    "MediaComponent",
    "MediaRecord",
    "Playable",
    "Season",
    "SeasonRecord",
]
