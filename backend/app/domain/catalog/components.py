"""Composite (GoF): a film is a leaf, a series is a tree series -> seasons -> episodes.

Duration and episode counts are computed the same way for any node, so the code that shows
"how long is it" or "what to play next" never checks whether it holds a film or a series.
"""

from abc import ABC, abstractmethod
from collections.abc import Iterator
from dataclasses import dataclass, field

from app.domain.enums import MediaKind


class MediaComponent(ABC):
    """Composite: Component."""

    title: str

    @abstractmethod
    def total_duration_min(self) -> int:
        """Total running time of this node and everything below it."""

    @abstractmethod
    def playables(self) -> Iterator["Playable"]:
        """Iterator: every playable leaf in watching order."""

    def playable_count(self) -> int:
        return sum(1 for _ in self.playables())


@dataclass(frozen=True)
class Playable(MediaComponent):
    """Composite: Leaf. Something the user can press "play" on: a film or an episode."""

    title: str
    duration_min: int
    video_url: str
    media_id: int
    episode_id: int | None = None
    season_number: int | None = None
    number: int | None = None

    def total_duration_min(self) -> int:
        return self.duration_min

    def playables(self) -> Iterator["Playable"]:
        yield self


@dataclass
class Season(MediaComponent):
    """Composite: Composite. Holds episodes."""

    title: str
    number: int
    children: list[Playable] = field(default_factory=list)

    def total_duration_min(self) -> int:
        return sum(child.total_duration_min() for child in self.children)

    def playables(self) -> Iterator[Playable]:
        for child in sorted(self.children, key=lambda episode: episode.number or 0):
            yield from child.playables()


@dataclass
class Media(MediaComponent):
    """Composite: Composite for a series (seasons below) or a wrapper of a single film."""

    id: int
    title: str
    kind: MediaKind
    is_premium: bool = False
    film: Playable | None = None
    seasons: list[Season] = field(default_factory=list)

    def total_duration_min(self) -> int:
        if self.film is not None:
            return self.film.total_duration_min()
        return sum(season.total_duration_min() for season in self.seasons)

    def playables(self) -> Iterator[Playable]:
        if self.film is not None:
            yield from self.film.playables()
            return
        for season in sorted(self.seasons, key=lambda item: item.number):
            yield from season.playables()

    def first_playable(self) -> Playable | None:
        return next(self.playables(), None)

    def find(self, episode_id: int | None) -> Playable | None:
        """The playable with this episode id (None means the film itself)."""
        return next((item for item in self.playables() if item.episode_id == episode_id), None)

    def next_after(self, episode_id: int | None) -> Playable | None:
        """The playable that follows the given one, or None for a film / the last episode."""
        items = list(self.playables())
        for index, item in enumerate(items[:-1]):
            if item.episode_id == episode_id:
                return items[index + 1]
        return None
