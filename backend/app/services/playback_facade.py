"""Facade (GoF): one entry point for "start watching" and "report progress".

start() uses the Composite tree, the plan (Abstract Factory), the stream chain (Proxy +
Decorator) and the view log; progress() publishes an event to the Observer listeners.
"""

from collections.abc import Callable
from datetime import datetime

from app.domain.catalog import Media as MediaTree
from app.domain.catalog import MediaAssembler, Playable
from app.domain.enums import MediaKind, Quality
from app.domain.errors import NotFoundError
from app.domain.events import EventPublisher, PlaybackEvent
from app.domain.streaming import StreamRequest, StreamSource
from app.models import User, ViewLog
from app.repositories.catalog_repository import MediaRepository
from app.repositories.viewing_repository import HistoryRepository, ViewLogRepository
from app.schemas.playback import AdBreakOut, PlaybackOut, ProgressIn, ProgressOut
from app.services.media_presenter import build_tree
from app.services.plan_service import PlanService

COMPLETED_SHARE = 0.95
MAX_DELTA_SEC = 120
SECONDS_IN_MINUTE = 60


class PlaybackFacade:
    def __init__(
        self,
        media: MediaRepository,
        history: HistoryRepository,
        views: ViewLogRepository,
        plans: PlanService,
        source: StreamSource,
        assembler: MediaAssembler,
        publisher: EventPublisher[PlaybackEvent],
        now: Callable[[], datetime],
    ) -> None:
        self._media = media
        self._history = history
        self._views = views
        self._plans = plans
        self._source = source
        self._assembler = assembler
        self._publisher = publisher
        self._now = now

    def start(
        self, user: User, media_id: int, episode_id: int | None, quality: Quality | None
    ) -> PlaybackOut:
        media = self._media.get(media_id)
        if media is None:
            raise NotFoundError("Title", media_id)
        tree = build_tree(media, self._assembler)
        playable = self._choose_playable(user, tree, episode_id)
        wanted = quality or (user.profile.preferred_quality if user.profile else None)
        request = StreamRequest(
            tree, playable, self._plans.current_plan(user), media.max_quality, wanted
        )
        stream = self._source.open(request)
        view = ViewLog(
            user_id=user.id,
            media_id=media.id,
            episode_id=playable.episode_id,
            quality=stream.quality.value,
            started_at=self._now(),
        )
        self._views.add(view)
        self._media.increment_views(media.id)
        self._views.commit()
        following = tree.next_after(playable.episode_id)
        return PlaybackOut(
            view_id=view.id,
            media_id=media.id,
            episode_id=playable.episode_id,
            title=media.title,
            subtitle=self._subtitle(playable),
            url=stream.url,
            quality=stream.quality,
            available_qualities=stream.available_qualities,
            ad_breaks=[
                AdBreakOut(at_sec=b.at_sec, length_sec=b.length_sec) for b in stream.ad_breaks
            ],
            duration_sec=playable.duration_min * SECONDS_IN_MINUTE,
            resume_position_sec=self._resume_position(user, media.id, playable),
            next_episode_id=following.episode_id if following else None,
        )

    def progress(self, user: User, view_id: int, data: ProgressIn) -> ProgressOut:
        view = self._views.get(view_id)
        if view is None or view.user_id != user.id:
            raise NotFoundError("Playback", view_id)
        media = self._media.get(view.media_id)
        assert media is not None  # the view log row cannot outlive its title (FK cascade)
        tree = build_tree(media, self._assembler)
        playable = tree.find(view.episode_id)
        if playable is None:
            raise NotFoundError("Episode", view.episode_id or 0)
        duration = playable.duration_min * SECONDS_IN_MINUTE
        completed = data.position_sec >= duration * COMPLETED_SHARE
        following = tree.next_after(playable.episode_id)
        previous = self._history.find(user.id, media.id, view.episode_id)
        was_completed = previous is not None and previous.completed
        self._publisher.publish(
            PlaybackEvent(
                user_id=user.id,
                view_id=view.id,
                media_id=media.id,
                media_title=media.title,
                episode_id=view.episode_id,
                position_sec=min(data.position_sec, duration),
                duration_sec=duration,
                watched_delta_sec=min(data.watched_delta_sec, MAX_DELTA_SEC),
                completed=completed,
                title_finished=completed and following is None and not was_completed,
                occurred_at=self._now(),
            )
        )
        return ProgressOut(
            completed=completed, next_episode_id=following.episode_id if following else None
        )

    def _choose_playable(self, user: User, tree: MediaTree, episode_id: int | None) -> Playable:
        if tree.kind == MediaKind.FILM:
            return self._require(tree.first_playable(), tree.id)
        if episode_id is not None:
            return self._require(tree.find(episode_id), episode_id)
        last = self._history.latest_for_media(user.id, tree.id)
        resumed = tree.find(last.episode_id) if last else None
        if resumed is not None and last is not None and last.completed:
            resumed = tree.next_after(resumed.episode_id) or resumed
        return self._require(resumed or tree.first_playable(), tree.id)

    def _resume_position(self, user: User, media_id: int, playable: Playable) -> int:
        entry = self._history.find(user.id, media_id, playable.episode_id)
        if entry is None or entry.completed:
            return 0
        return entry.position_sec

    @staticmethod
    def _require(playable: Playable | None, entity_id: int) -> Playable:
        if playable is None:
            raise NotFoundError("Playable item", entity_id)
        return playable

    @staticmethod
    def _subtitle(playable: Playable) -> str | None:
        if playable.episode_id is None:
            return None
        return f"Сезон {playable.season_number}, серія {playable.number}: {playable.title}"
