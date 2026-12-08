import hmac
import json
import os
import threading
import time
from math import ceil

from fastapi import Header, HTTPException


_rate_limit_state: dict[str, tuple[float, int]] = {}
_rate_limit_lock = threading.Lock()


def load_api_keys() -> dict[str, str]:
    raw_value = os.getenv("API_KEYS_JSON", "")
    if not raw_value:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "auth_not_configured",
                "message": "API key authentication is not configured",
            },
        )
    try:
        values = json.loads(raw_value)
    except json.JSONDecodeError as exc:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "auth_configuration_error",
                "message": "API key configuration is invalid",
            },
        ) from exc
    if not isinstance(values, dict) or not values:
        raise HTTPException(
            status_code=503,
            detail={
                "code": "auth_configuration_error",
                "message": "API key configuration must be a non-empty JSON object",
            },
        )
    if any(not isinstance(key, str) or not key or not isinstance(user, str) or not user for key, user in values.items()):
        raise HTTPException(
            status_code=503,
            detail={
                "code": "auth_configuration_error",
                "message": "Each API key must map to a non-empty user ID",
            },
        )
    return values


def check_rate_limit(api_key: str) -> None:
    limit = max(1, int(os.getenv("RATE_LIMIT_REQUESTS", "60")))
    window = max(1, int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "60")))
    now = time.monotonic()
    with _rate_limit_lock:
        started_at, count = _rate_limit_state.get(api_key, (now, 0))
        if now - started_at >= window:
            started_at, count = now, 0
        if count >= limit:
            retry_after = max(1, ceil(window - (now - started_at)))
            raise HTTPException(
                status_code=429,
                detail={
                    "code": "rate_limit_exceeded",
                    "message": "Too many requests. Try again later.",
                },
                headers={"Retry-After": str(retry_after)},
            )
        _rate_limit_state[api_key] = (started_at, count + 1)


def authenticate(x_api_key: str | None = Header(default=None, alias="X-API-Key")) -> str:
    if not x_api_key:
        raise HTTPException(
            status_code=401,
            detail={"code": "missing_api_key", "message": "X-API-Key header is required"},
        )
    api_keys = load_api_keys()
    user_id = None
    for configured_key, configured_user in api_keys.items():
        if hmac.compare_digest(configured_key.encode("utf-8"), x_api_key.encode("utf-8")):
            user_id = configured_user
            break
    if user_id is None:
        raise HTTPException(
            status_code=401,
            detail={"code": "invalid_api_key", "message": "API key is not valid"},
        )
    check_rate_limit(x_api_key)
    return user_id
