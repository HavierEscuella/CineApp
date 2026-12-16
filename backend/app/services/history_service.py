"""The viewer's watch history ("continue watching")."""

from app.models import User
from app.repositories.viewing_repository import HistoryRepository
from app.schemas.catalog import MediaCard
from app.schemas.playback import HistoryItem

DEFAULT_HISTORY_SIZE = 20


class HistoryService:
    def __init__(self, history: HistoryRepository) -> None:
        self._history = history

    def recent(self, user: User, limit: int = DEFAULT_HISTORY_SIZE) -> list[HistoryItem]:
        return [
            HistoryItem(
                media=MediaCard.model_validate(entry.media),
                episode_id=entry.episode_id,
                episode_title=entry.episode.title if entry.episode else None,
                position_sec=entry.position_sec,
                duration_sec=entry.duration_sec,
                completed=entry.completed,
                updated_at=entry.updated_at,
            )
            for entry in self._history.recent(user.id, limit)
        ]

    def clear_title(self, user: User, media_id: int) -> None:
        self._history.delete_for_media(user.id, media_id)
        self._history.commit()
