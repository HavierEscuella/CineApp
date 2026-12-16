"""Converts ORM media into the Composite tree and into API schemas."""

from app.domain.catalog import EpisodeRecord, MediaAssembler, MediaRecord, SeasonRecord
from app.domain.catalog import Media as MediaTree
from app.models import Media
from app.schemas.catalog import MediaCard, MediaDetail, ViewerState


def to_record(media: Media) -> MediaRecord:
    seasons = [
        SeasonRecord(
            number=season.number,
            title=season.title,
            episodes=[
                EpisodeRecord(e.id, e.number, e.title, e.duration_min, e.video_url)
                for e in season.episodes
            ],
        )
        for season in media.seasons
    ]
    return MediaRecord(
        id=media.id,
        title=media.title,
        kind=media.kind,
        is_premium=media.is_premium,
        duration_min=media.duration_min,
        video_url=media.video_url,
        seasons=seasons,
    )


def build_tree(media: Media, assembler: MediaAssembler) -> MediaTree:
    return assembler.assemble(to_record(media))


def to_card(media: Media) -> MediaCard:
    return MediaCard.model_validate(media)


def to_detail(
    media: Media,
    tree: MediaTree,
    user_rating: tuple[float | None, int] = (None, 0),
    viewer: ViewerState | None = None,
) -> MediaDetail:
    card = MediaCard.model_validate(media).model_dump()
    return MediaDetail(
        **card,
        description=media.description,
        max_quality=media.max_quality,
        total_duration_min=tree.total_duration_min(),
        playable_count=tree.playable_count(),
        view_count=media.view_count,
        user_rating=user_rating[0],
        votes=user_rating[1],
        seasons=[
            {"id": s.id, "number": s.number, "title": s.title, "episodes": s.episodes}
            for s in media.seasons
        ],
        viewer=viewer,
    )
