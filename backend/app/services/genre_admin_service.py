"""Admin use cases for genres."""

from app.domain.errors import DuplicateNameError, NotFoundError
from app.models import Genre
from app.repositories.catalog_repository import GenreRepository
from app.schemas.catalog import GenreIn


class GenreAdminService:
    def __init__(self, genres: GenreRepository) -> None:
        self._genres = genres

    def create(self, data: GenreIn) -> Genre:
        name = data.name.strip()
        if self._genres.get_by_name(name) is not None:
            raise DuplicateNameError("Genre", name)
        genre = Genre(name=name)
        self._genres.add(genre)
        self._genres.commit()
        return genre

    def update(self, genre_id: int, data: GenreIn) -> Genre:
        genre = self._get(genre_id)
        name = data.name.strip()
        existing = self._genres.get_by_name(name)
        if existing is not None and existing.id != genre.id:
            raise DuplicateNameError("Genre", name)
        genre.name = name
        self._genres.commit()
        return genre

    def delete(self, genre_id: int) -> None:
        self._genres.delete(self._get(genre_id))
        self._genres.commit()

    def _get(self, genre_id: int) -> Genre:
        genre = self._genres.get(genre_id)
        if genre is None:
            raise NotFoundError("Genre", genre_id)
        return genre
