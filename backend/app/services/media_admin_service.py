"""Admin use cases for films and series; a new title is announced through the Observer."""

from app.domain.errors import NotFoundError, ValidationError
from app.domain.events import EventPublisher, MediaPublishedEvent
from app.models import Genre, Media
from app.repositories.catalog_repository import GenreRepository, MediaRepository
from app.schemas.catalog import MediaIn

PLAIN_FIELDS = (
    "title", "description", "year", "country", "poster_url", "rating", "is_premium",
    "max_quality", "duration_min", "video_url",
)  # fmt: skip


class MediaAdminService:
    def __init__(
        self,
        media: MediaRepository,
        genres: GenreRepository,
        publisher: EventPublisher[MediaPublishedEvent],
    ) -> None:
        self._media = media
        self._genres = genres
        self._publisher = publisher

    def create(self, data: MediaIn) -> Media:
        media = Media(kind=data.kind)
        self._fill(media, data)
        self._media.add(media)
        self._media.commit()
        event = MediaPublishedEvent(media.id, media.title, frozenset(g.id for g in media.genres))
        self._publisher.publish(event)
        return media

    def update(self, media_id: int, data: MediaIn) -> Media:
        media = self._get(media_id)
        if media.kind != data.kind:
            raise ValidationError("The kind of a title cannot be changed")
        self._fill(media, data)
        self._media.commit()
        return media

    def delete(self, media_id: int) -> None:
        self._media.delete(self._get(media_id))
        self._media.commit()

    def _get(self, media_id: int) -> Media:
        media = self._media.get(media_id)
        if media is None:
            raise NotFoundError("Title", media_id)
        return media

    def _fill(self, media: Media, data: MediaIn) -> None:
        for name in PLAIN_FIELDS:
            setattr(media, name, getattr(data, name))
        media.genres = self._load_genres(data.genre_ids)

    def _load_genres(self, genre_ids: list[int]) -> list[Genre]:
        genres = self._genres.by_ids(genre_ids)
        if len(genres) != len(set(genre_ids)):
            raise ValidationError("Some genres do not exist")
        return genres
