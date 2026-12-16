"""Abstract Factory, Proxy and Decorator tests."""

import pytest

from app.domain.catalog import MediaAssembler, MediaRecord
from app.domain.enums import MediaKind, PlanType, Quality
from app.domain.errors import PremiumRequiredError
from app.domain.plans import (
    CappedQualityPolicy,
    NoAdPolicy,
    PeriodicAdPolicy,
    PlanFactoryProvider,
    qualities_up_to,
)
from app.domain.streaming import StreamRequest, build_stream_source

URL = "https://video.test/film.mp4"
PROVIDER = PlanFactoryProvider()


def make_request(
    plan_type: PlanType, premium: bool = False, quality: Quality | None = None
) -> StreamRequest:
    record = MediaRecord(1, "Film", MediaKind.FILM, premium, duration_min=35, video_url=URL)
    media = MediaAssembler().assemble(record)
    playable = media.first_playable()
    assert playable is not None
    plan = PROVIDER.for_type(plan_type).create_plan()
    return StreamRequest(media, playable, plan, Quality.P2160, quality)


def test_free_factory_creates_capped_quality_and_ads() -> None:
    plan = PROVIDER.for_type(PlanType.FREE).create_plan()

    assert isinstance(plan.quality_policy, CappedQualityPolicy)
    assert plan.quality_policy.max_quality == Quality.P720
    assert isinstance(plan.ad_policy, PeriodicAdPolicy)
    assert not plan.allows_premium_content


def test_premium_factory_creates_full_quality_without_ads() -> None:
    plan = PROVIDER.for_type(PlanType.PREMIUM).create_plan()

    assert plan.quality_policy.max_quality == Quality.P2160
    assert isinstance(plan.ad_policy, NoAdPolicy)
    assert plan.allows_premium_content and plan.price_uah > 0


def test_provider_lists_all_plans() -> None:
    assert {plan.type for plan in PROVIDER.all_plans()} == {PlanType.FREE, PlanType.PREMIUM}


def test_free_user_is_capped_to_720p_even_when_asking_for_4k() -> None:
    stream = build_stream_source().open(make_request(PlanType.FREE, quality=Quality.P2160))

    assert stream.quality == Quality.P720
    assert Quality.P1080 not in stream.available_qualities


def test_premium_user_gets_requested_quality_and_no_ads() -> None:
    stream = build_stream_source().open(make_request(PlanType.PREMIUM, quality=Quality.P1080))

    assert stream.quality == Quality.P1080
    assert stream.ad_breaks == []
    assert stream.url.endswith("quality=1080p")


def test_default_quality_is_best_allowed() -> None:
    assert build_stream_source().open(make_request(PlanType.FREE)).quality == Quality.P720
    assert build_stream_source().open(make_request(PlanType.PREMIUM)).quality == Quality.P2160


def test_free_user_gets_ad_breaks_every_ten_minutes() -> None:
    stream = build_stream_source().open(make_request(PlanType.FREE))

    assert [item.at_sec for item in stream.ad_breaks] == [0, 600, 1200, 1800]


def test_proxy_blocks_premium_title_for_free_plan() -> None:
    with pytest.raises(PremiumRequiredError):
        build_stream_source().open(make_request(PlanType.FREE, premium=True))


def test_premium_title_is_open_for_premium_plan() -> None:
    assert build_stream_source().open(make_request(PlanType.PREMIUM, premium=True)).url


def test_policy_falls_back_when_file_is_smaller_than_requested() -> None:
    policy = CappedQualityPolicy(Quality.P2160)

    assert policy.choose(Quality.P1080, qualities_up_to(Quality.P720)) == Quality.P720
    assert CappedQualityPolicy(Quality.P480).choose(None, [Quality.P720]) == Quality.P720
