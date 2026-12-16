"""MediaAssembler (GRASP Pure Fabrication, Factory Method): ORM rows -> Composite tree."""

from dataclasses import dataclass, field

from app.domain.catalog.components import Media, Playable, Season
from app.domain.enums import MediaKind
from app.domain.errors import BusinessRuleError


@dataclass(frozen=True)
class EpisodeRecord:
    id: int
    number: int
    title: str
    duration_min: int
    video_url: str


@dataclass(frozen=True)
class SeasonRecord:
    number: int
    title: str
    episodes: list[EpisodeRecord] = field(default_factory=list)


@dataclass(frozen=True)
class MediaRecord:
    """Plain snapshot of a media row; the domain never touches ORM objects."""

    id: int
    title: str
    kind: MediaKind
    is_premium: bool
    duration_min: int | None = None
    video_url: str | None = None
    seasons: list[SeasonRecord] = field(default_factory=list)


class MediaAssembler:
    """Builds a Film (leaf) or a Series (tree) depending on the record kind."""

    def assemble(self, record: MediaRecord) -> Media:
        if record.kind == MediaKind.FILM:
            return self._film(record)
        return self._series(record)

    def _film(self, record: MediaRecord) -> Media:
        if record.duration_min is None or record.video_url is None:
            raise BusinessRuleError(f"Film «{record.title}» needs a duration and a video url")
        film = Playable(
            title=record.title,
            duration_min=record.duration_min,
            video_url=record.video_url,
            media_id=record.id,
        )
        return Media(record.id, record.title, record.kind, record.is_premium, film=film)

    def _series(self, record: MediaRecord) -> Media:
        seasons = [self._season(record, season) for season in record.seasons]
        return Media(record.id, record.title, record.kind, record.is_premium, seasons=seasons)

    @staticmethod
    def _season(record: MediaRecord, season: SeasonRecord) -> Season:
        episodes = [
            Playable(
                title=episode.title,
                duration_min=episode.duration_min,
                video_url=episode.video_url,
                media_id=record.id,
                episode_id=episode.id,
                season_number=season.number,
                number=episode.number,
            )
            for episode in season.episodes
        ]
        return Season(title=season.title, number=season.number, children=episodes)
