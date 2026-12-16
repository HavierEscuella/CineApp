"""Strategy tests: each strategy on known numbers, plus strategy selection in the engine."""

import pytest

from app.domain.recommendations import (
    Candidate,
    FavoriteGenresStrategy,
    PopularityStrategy,
    RecommendationEngine,
    UserTaste,
    WatchedGenresStrategy,
)

DRAMA, SCI_FI, COMEDY = 1, 2, 3


def candidate(
    media_id: int, genres: set[int], rating: float = 5.0, popularity: int = 0
) -> Candidate:
    return Candidate(media_id, frozenset(genres), rating, popularity, 2020)


def test_watched_genres_prefers_the_most_watched_genre() -> None:
    taste = UserTaste(genre_weights={SCI_FI: 9.0, DRAMA: 1.0})

    scores = WatchedGenresStrategy()
    assert scores.score(candidate(1, {SCI_FI}), taste) > scores.score(candidate(2, {DRAMA}), taste)
    assert scores.score(candidate(3, {COMEDY}), taste) == pytest.approx(0.05)


def test_favorite_genres_counts_shared_genres() -> None:
    taste = UserTaste(favorite_genre_ids=frozenset({DRAMA, COMEDY}))

    both = FavoriteGenresStrategy().score(candidate(1, {DRAMA, COMEDY}), taste)
    one = FavoriteGenresStrategy().score(candidate(2, {DRAMA}), taste)

    assert both == pytest.approx(1.05) and one == pytest.approx(0.55)


def test_popularity_rewards_rating_and_views() -> None:
    strategy = PopularityStrategy()

    assert strategy.score(candidate(1, set(), 9, 500), UserTaste()) > strategy.score(
        candidate(2, set(), 5, 0), UserTaste()
    )


def test_engine_selects_strategy_by_available_data() -> None:
    engine = RecommendationEngine()

    assert engine.select_strategy(UserTaste(genre_weights={DRAMA: 1})).name == "watched-genres"
    assert (
        engine.select_strategy(UserTaste(favorite_genre_ids=frozenset({1}))).name
        == "favorite-genres"
    )
    assert engine.select_strategy(UserTaste()).name == "popular"


def test_engine_skips_watched_titles_and_applies_limit() -> None:
    taste = UserTaste(genre_weights={SCI_FI: 1.0}, watched_media_ids=frozenset({1}))
    items = [candidate(1, {SCI_FI}), candidate(2, {SCI_FI}), candidate(3, {DRAMA})]

    result = RecommendationEngine().recommend(items, taste, limit=1)

    assert [item.media_id for item in result] == [2]
    assert result[0].strategy == "watched-genres"
