"""Composite, iterator and assembler tests on a small series."""

import pytest

from app.domain.catalog import (
    EpisodeRecord,
    MediaAssembler,
    MediaRecord,
    SeasonRecord,
)
from app.domain.enums import MediaKind
from app.domain.errors import BusinessRuleError

URL = "https://video.test/file.mp4"


def series_record() -> MediaRecord:
    return MediaRecord(
        id=1,
        title="Show",
        kind=MediaKind.SERIES,
        is_premium=False,
        seasons=[
            SeasonRecord(2, "S2", [EpisodeRecord(21, 1, "Two-one", 40, URL)]),
            SeasonRecord(
                1,
                "S1",
                [
                    EpisodeRecord(12, 2, "One-two", 30, URL),
                    EpisodeRecord(11, 1, "One-one", 20, URL),
                ],
            ),
        ],
    )


def film_record() -> MediaRecord:
    return MediaRecord(2, "Film", MediaKind.FILM, False, duration_min=100, video_url=URL)


def test_series_duration_is_sum_of_all_episodes() -> None:
    media = MediaAssembler().assemble(series_record())

    assert media.total_duration_min() == 90
    assert media.playable_count() == 3


def test_playables_follow_season_and_episode_order() -> None:
    media = MediaAssembler().assemble(series_record())

    assert [item.title for item in media.playables()] == ["One-one", "One-two", "Two-one"]


def test_film_is_a_single_playable_leaf() -> None:
    media = MediaAssembler().assemble(film_record())

    assert media.total_duration_min() == 100
    assert media.first_playable() is not None
    assert media.find(None) is media.first_playable()


def test_next_after_crosses_season_boundary() -> None:
    media = MediaAssembler().assemble(series_record())

    following = media.next_after(12)

    assert following is not None and following.episode_id == 21


def test_next_after_last_episode_and_film_is_none() -> None:
    assembler = MediaAssembler()

    assert assembler.assemble(series_record()).next_after(21) is None
    assert assembler.assemble(film_record()).next_after(None) is None


def test_find_unknown_episode_returns_none() -> None:
    assert MediaAssembler().assemble(series_record()).find(999) is None


def test_film_without_video_is_rejected() -> None:
    record = MediaRecord(3, "Broken", MediaKind.FILM, False, duration_min=90)

    with pytest.raises(BusinessRuleError):
        MediaAssembler().assemble(record)
