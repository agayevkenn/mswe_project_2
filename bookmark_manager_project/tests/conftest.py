import json

import pytest
from fastapi.testclient import TestClient

from src.auth import _rate_limit_state
from src.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "bookmarks.db"))
    monkeypatch.setenv(
        "API_KEYS_JSON",
        json.dumps({"test-key-one": "user-one", "test-key-two": "user-two"}),
    )
    monkeypatch.setenv("RATE_LIMIT_REQUESTS", "60")
    monkeypatch.setenv("RATE_LIMIT_WINDOW_SECONDS", "60")
    _rate_limit_state.clear()
    with TestClient(app) as test_client:
        yield test_client


def auth_headers(api_key="test-key-one"):
    return {"X-API-Key": api_key}
