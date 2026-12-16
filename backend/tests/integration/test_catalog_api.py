"""Public catalog over HTTP: search, filters, details."""

from fastapi.testclient import TestClient


SEARCH = "/api/media"


def titles(client: TestClient, **params: object) -> list[str]:
    response = client.get(SEARCH, params={"limit": 100, **params})  # type: ignore[arg-type]
    assert response.status_code == 200, response.text
    return [item["title"] for item in response.json()["items"]]


def test_seed_creates_catalog_and_is_idempotent(client: TestClient, seeded: None) -> None:
    page = client.get(SEARCH, params={"limit": 100}).json()

    assert page["total"] == 18
    assert len(client.get("/api/genres").json()) == 10


def test_filter_by_kind(client: TestClient, seeded: None) -> None:
    assert len(titles(client, kind="SERIES")) == 4
    assert "Шерлок" not in titles(client, kind="FILM")


def test_text_search_matches_title_and_description(client: TestClient, seeded: None) -> None:
    assert titles(client, q="Дюна") == ["Дюна"]
    assert "Відьмак" in titles(client, q="монстрів")


def test_filter_by_genre_year_country_and_rating(client: TestClient, seeded: None) -> None:
    genres = {g["name"]: g["id"] for g in client.get("/api/genres").json()}

    assert "Інтерстеллар" in titles(client, genre_id=genres["Фантастика"])
    assert titles(client, year_from=2019, year_to=2019, kind="FILM") == ["Паразити"]
    assert set(titles(client, country="Україна")) == {"Слуга народу"}
    assert all(t != "Паразити" for t in titles(client, min_rating=9))


def test_filter_premium_only(client: TestClient, seeded: None) -> None:
    free = titles(client, premium=False)

    assert "Дюна" not in free and "Темний лицар" in free
    assert "Дюна" in titles(client, premium=True)


def test_sorting(client: TestClient, seeded: None) -> None:
    by_rating = client.get(SEARCH, params={"sort": "RATING", "limit": 3}).json()["items"]
    by_title = titles(client, sort="TITLE")

    assert by_rating[0]["title"] == "Чорнобиль"
    assert by_title == sorted(by_title)


def test_pagination(client: TestClient, seeded: None) -> None:
    page = client.get(SEARCH, params={"limit": 5, "offset": 15}).json()

    assert len(page["items"]) == 3 and page["total"] == 18


def test_invalid_year_range_returns_422(client: TestClient, seeded: None) -> None:
    response = client.get(SEARCH, params={"year_from": 2020, "year_to": 2010})

    assert response.status_code == 422


def test_series_detail_has_tree_and_total_duration(client: TestClient, seeded: None) -> None:
    sherlock = client.get(SEARCH, params={"q": "Шерлок", "kind": "SERIES"}).json()["items"][0]

    detail = client.get(f"/api/media/{sherlock['id']}").json()

    assert [season["number"] for season in detail["seasons"]] == [1, 2]
    assert detail["playable_count"] == 6 and detail["total_duration_min"] == 6 * 88
    assert detail["viewer"] is None


def test_film_detail_and_missing_title(client: TestClient, seeded: None) -> None:
    film = client.get(SEARCH, params={"q": "Паразити"}).json()["items"][0]

    detail = client.get(f"/api/media/{film['id']}").json()

    assert detail["total_duration_min"] == 132 and detail["seasons"] == []
    assert client.get("/api/media/9999").status_code == 404


def test_filters_endpoint(client: TestClient, seeded: None) -> None:
    filters = client.get("/api/catalog/filters").json()

    assert "Україна" in filters["countries"]
    assert (filters["min_year"], filters["max_year"]) == (1965, 2021)
    assert len(filters["genres"]) == 10


def test_filters_on_empty_catalog(client: TestClient) -> None:
    filters = client.get("/api/catalog/filters").json()

    assert filters["min_year"] is None and filters["countries"] == []


def test_admin_scripts_seed_is_safe_to_run_twice(
    client: TestClient, seeded: None, db_session  # type: ignore[no-untyped-def]
) -> None:
    from app.core.config import Settings
    from scripts.seed import seed

    seed(db_session, Settings(admin_email="seed@example.com"))

    assert client.get(SEARCH).json()["total"] == 18
