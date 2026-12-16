"""Proxy and Decorator (GoF) around the real video source.

    AdInsertionDecorator -> AccessControlProxy -> StoredStreamSource

* StoredStreamSource (Real Subject) knows where the file is and builds the stream address.
* AccessControlProxy (Proxy) checks the subscription and clamps the quality before delegating.
* AdInsertionDecorator (Decorator) adds the plan's ad breaks to whatever stream it gets.
All three implement StreamSource, so the caller sees one object (Liskov, Dependency Inversion).
"""

from dataclasses import replace
from typing import Protocol

from app.domain.errors import PremiumRequiredError
from app.domain.plans import qualities_up_to
from app.domain.streaming.stream import Stream, StreamRequest


class StreamSource(Protocol):
    """Proxy: Subject interface."""

    def open(self, request: StreamRequest) -> Stream: ...


class StoredStreamSource:
    """Proxy: Real Subject. Uses the quality that was already chosen by the proxy."""

    def open(self, request: StreamRequest) -> Stream:
        available = qualities_up_to(request.source_max_quality)
        quality = request.quality or available[-1]
        separator = "&" if "?" in request.playable.video_url else "?"
        url = f"{request.playable.video_url}{separator}quality={quality.value}"
        return Stream(
            url=url,
            quality=quality,
            available_qualities=available,
            duration_min=request.playable.duration_min,
        )


class AccessControlProxy:
    """Proxy: guards the real source with subscription and quality rules."""

    def __init__(self, source: StreamSource) -> None:
        self._source = source

    def open(self, request: StreamRequest) -> Stream:
        if request.media.is_premium and not request.plan.allows_premium_content:
            raise PremiumRequiredError(request.media.title)
        policy = request.plan.quality_policy
        available = qualities_up_to(request.source_max_quality)
        chosen = policy.choose(request.quality, available)
        stream = self._source.open(replace(request, quality=chosen))
        allowed = [
            item for item in stream.available_qualities if item.height <= policy.max_quality.height
        ]
        return replace(stream, available_qualities=allowed or [stream.quality])


class AdInsertionDecorator:
    """Decorator: adds ad breaks according to the viewer's plan."""

    def __init__(self, source: StreamSource) -> None:
        self._source = source

    def open(self, request: StreamRequest) -> Stream:
        stream = self._source.open(request)
        breaks = request.plan.ad_policy.ad_breaks(stream.duration_min)
        return replace(stream, ad_breaks=breaks)


def build_stream_source() -> StreamSource:
    """Wires the chain once; the facade only sees the outer decorator."""
    return AdInsertionDecorator(AccessControlProxy(StoredStreamSource()))
