import json

from fastapi.testclient import TestClient

from src.auth import _rate_limit_state
from src.main import app


def headers(api_key="test-key-one"):
    return {"X-API-Key": api_key}


def payload(url="https://example.com", title="Example", tags=None):
    return {"url": url, "title": title, "tags": tags or []}


def test_health_returns_database_status(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


def test_api_key_is_required(client):
    response = client.get("/v1/bookmarks")
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "missing_api_key"


def test_create_and_list_bookmarks(client):
    created = client.post("/v1/bookmarks", json=payload(tags=["Work", "Reading"]), headers=headers())
    assert created.status_code == 201
    body = created.json()
    assert body["title"] == "Example"
    assert body["tags"] == ["reading", "work"]
    listed = client.get("/v1/bookmarks", headers=headers())
    assert listed.status_code == 200
    assert len(listed.json()) == 1
    assert listed.json()[0]["id"] == body["id"]


def test_bookmark_can_be_filtered_and_searched(client):
    client.post("/v1/bookmarks", json=payload("https://python.org", "Python guide", ["coding"]), headers=headers())
    client.post("/v1/bookmarks", json=payload("https://example.org", "Travel ideas", ["travel"]), headers=headers())
    by_tag = client.get("/v1/bookmarks?tag=coding", headers=headers())
    by_text = client.get("/v1/bookmarks?q=Python", headers=headers())
    assert len(by_tag.json()) == 1
    assert by_tag.json()[0]["title"] == "Python guide"
    assert len(by_text.json()) == 1
    assert by_text.json()[0]["url"] == "https://python.org/"


def test_bookmarks_are_private_to_each_api_key(client):
    created = client.post("/v1/bookmarks", json=payload(), headers=headers("test-key-one"))
    bookmark_id = created.json()["id"]
    other_user = client.get(f"/v1/bookmarks/{bookmark_id}", headers=headers("test-key-two"))
    assert other_user.status_code == 404
    assert client.get("/v1/bookmarks", headers=headers("test-key-two")).json() == []


def test_update_and_delete_bookmark(client):
    created = client.post("/v1/bookmarks", json=payload(), headers=headers())
    bookmark_id = created.json()["id"]
    updated = client.put(
        f"/v1/bookmarks/{bookmark_id}",
        json=payload("https://updated.example", "Updated", ["new"]),
        headers=headers(),
    )
    assert updated.status_code == 200
    assert updated.json()["title"] == "Updated"
    assert updated.json()["tags"] == ["new"]
    deleted = client.delete(f"/v1/bookmarks/{bookmark_id}", headers=headers())
    assert deleted.status_code == 204
    missing = client.get(f"/v1/bookmarks/{bookmark_id}", headers=headers())
    assert missing.status_code == 404


def test_duplicate_url_returns_conflict(client):
    first = client.post("/v1/bookmarks", json=payload(), headers=headers())
    second = client.post("/v1/bookmarks", json=payload(title="Another title"), headers=headers())
    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json()["error"]["code"] == "duplicate_bookmark"


def test_invalid_input_returns_consistent_validation_error(client):
    response = client.post(
        "/v1/bookmarks",
        json={"url": "javascript:alert(1)", "title": "   ", "unexpected": "value"},
        headers=headers(),
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"
    assert isinstance(response.json()["error"]["details"], list)


def test_pagination_limits_are_validated(client):
    response = client.get("/v1/bookmarks?limit=500", headers=headers())
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_rate_limit_returns_429(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "limited.db"))
    monkeypatch.setenv("API_KEYS_JSON", json.dumps({"test-key-one": "user-one"}))
    monkeypatch.setenv("RATE_LIMIT_REQUESTS", "1")
    monkeypatch.setenv("RATE_LIMIT_WINDOW_SECONDS", "60")
    _rate_limit_state.clear()
    with TestClient(app) as limited_client:
        first = limited_client.get("/v1/bookmarks", headers=headers())
        second = limited_client.get("/v1/bookmarks", headers=headers())
    assert first.status_code == 200
    assert second.status_code == 429
    assert second.headers["Retry-After"]
