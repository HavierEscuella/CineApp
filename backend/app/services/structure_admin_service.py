"""Admin use cases for the seasons and episodes of a series."""

from app.domain.enums import MediaKind
from app.domain.errors import ConflictError, NotFoundError, ValidationError
from app.models import Episode, Season
from app.repositories.catalog_repository import MediaRepository
from app.schemas.catalog import EpisodeIn, SeasonIn


class StructureAdminService:
    def __init__(self, media: MediaRepository) -> None:
        self._media = media

    def add_season(self, media_id: int, data: SeasonIn) -> Season:
        media = self._media.get(media_id)
        if media is None:
            raise NotFoundError("Title", media_id)
        if media.kind != MediaKind.SERIES:
            raise ValidationError("Only a series has seasons")
        if any(season.number == data.number for season in media.seasons):
            raise ConflictError(f"Season {data.number} already exists")
        season = Season(media_id=media_id, number=data.number, title=data.title)
        self._media.add(season)
        self._media.commit()
        return season

    def update_season(self, season_id: int, data: SeasonIn) -> Season:
        season = self._season(season_id)
        taken = any(
            other.number == data.number and other.id != season.id for other in season.media.seasons
        )
        if taken:
            raise ConflictError(f"Season {data.number} already exists")
        season.number, season.title = data.number, data.title
        self._media.commit()
        return season

    def delete_season(self, season_id: int) -> None:
        self._media.delete(self._season(season_id))
        self._media.commit()

    def add_episode(self, season_id: int, data: EpisodeIn) -> Episode:
        season = self._season(season_id)
        if any(episode.number == data.number for episode in season.episodes):
            raise ConflictError(f"Episode {data.number} already exists")
        episode = Episode(season_id=season_id, **data.model_dump())
        self._media.add(episode)
        self._media.commit()
        return episode

    def update_episode(self, episode_id: int, data: EpisodeIn) -> Episode:
        episode = self._episode(episode_id)
        taken = any(
            other.number == data.number and other.id != episode.id
            for other in episode.season.episodes
        )
        if taken:
            raise ConflictError(f"Episode {data.number} already exists")
        for field, value in data.model_dump().items():
            setattr(episode, field, value)
        self._media.commit()
        return episode

    def delete_episode(self, episode_id: int) -> None:
        self._media.delete(self._episode(episode_id))
        self._media.commit()

    def _season(self, season_id: int) -> Season:
        season = self._media.get_season(season_id)
        if season is None:
            raise NotFoundError("Season", season_id)
        return season

    def _episode(self, episode_id: int) -> Episode:
        episode = self._media.get_episode(episode_id)
        if episode is None:
            raise NotFoundError("Episode", episode_id)
        return episode
