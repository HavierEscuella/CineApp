"""Helpers that look titles up in the seeded catalog."""

from typing import Any

from fastapi.testclient import TestClient


def find_title(client: TestClient, title: str) -> dict[str, Any]:
    items = client.get("/api/media", params={"q": title, "limit": 100}).json()["items"]
    match = next(item for item in items if item["title"] == title)
    detail: dict[str, Any] = client.get(f"/api/media/{match['id']}").json()
    return detail


def episode_ids(detail: dict[str, Any]) -> list[int]:
    return [e["id"] for season in detail["seasons"] for e in season["episodes"]]
