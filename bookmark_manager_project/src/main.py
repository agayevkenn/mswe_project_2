import json
import logging
import time
from collections.abc import Callable
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from src.auth import authenticate
from src.database import (
    DuplicateBookmarkError,
    check_database,
    create_bookmark,
    delete_bookmark,
    get_bookmark,
    list_bookmarks,
    update_bookmark,
)
from src.schemas import BookmarkInput, BookmarkOutput, ErrorResponse, HealthOutput


logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("bookmark_manager")
app = FastAPI(
    title="Bookmark Manager API",
    description="A small REST API for saving and managing personal bookmarks.",
    version="1.0.0",
    openapi_tags=[{"name": "Bookmarks"}, {"name": "Health"}],
)


def error_response(code: str, message: str, details: list[dict[str, str]] | None = None) -> dict[str, Any]:
    return {"error": {"code": code, "message": message, "details": details}}


@app.middleware("http")
async def log_requests(request: Request, call_next: Callable[..., Any]) -> Response:
    started = time.perf_counter()
    status_code = 500
    try:
        response = await call_next(request)
        status_code = response.status_code
        return response
    finally:
        duration_ms = round((time.perf_counter() - started) * 1000, 2)
        logger.info(
            json.dumps(
                {
                    "event": "http_request",
                    "method": request.method,
                    "path": request.url.path,
                    "status_code": status_code,
                    "duration_ms": duration_ms,
                }
            )
        )


@app.exception_handler(HTTPException)
async def handle_http_exception(request: Request, exc: HTTPException) -> JSONResponse:
    if isinstance(exc.detail, dict):
        code = str(exc.detail.get("code", "http_error"))
        message = str(exc.detail.get("message", "Request failed"))
    else:
        code = "http_error"
        message = str(exc.detail)
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response(code, message),
        headers=exc.headers,
    )


@app.exception_handler(RequestValidationError)
async def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
    details = [
        {
            "field": ".".join(str(part) for part in item["loc"]),
            "message": item["msg"],
        }
        for item in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content=error_response("validation_error", "Request validation failed", details),
    )


@app.exception_handler(Exception)
async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
    logger.error(json.dumps({"event": "application_error", "error_type": type(exc).__name__}))
    return JSONResponse(
        status_code=500,
        content=error_response("internal_error", "An unexpected error occurred"),
    )


@app.get("/health", response_model=HealthOutput, tags=["Health"])
def health() -> dict[str, str]:
    try:
        check_database()
        return {"status": "ok", "database": "ok"}
    except Exception as exc:
        logger.error(json.dumps({"event": "health_check_failed", "error_type": type(exc).__name__}))
        raise HTTPException(
            status_code=503,
            detail={"code": "database_unavailable", "message": "Database is not available"},
        ) from exc


@app.post(
    "/v1/bookmarks",
    response_model=BookmarkOutput,
    status_code=201,
    tags=["Bookmarks"],
    responses={401: {"model": ErrorResponse}, 409: {"model": ErrorResponse}, 422: {"model": ErrorResponse}, 429: {"model": ErrorResponse}},
)
def create_new_bookmark(
    bookmark: BookmarkInput,
    owner_id: str = Depends(authenticate),
) -> dict[str, Any]:
    try:
        return create_bookmark(owner_id, str(bookmark.url), bookmark.title, bookmark.tags)
    except DuplicateBookmarkError as exc:
        raise HTTPException(
            status_code=409,
            detail={"code": "duplicate_bookmark", "message": "This URL is already saved"},
        ) from exc


@app.get(
    "/v1/bookmarks",
    response_model=list[BookmarkOutput],
    tags=["Bookmarks"],
    responses={401: {"model": ErrorResponse}, 422: {"model": ErrorResponse}, 429: {"model": ErrorResponse}},
)
def get_bookmarks(
    tag: str | None = Query(default=None, min_length=1, max_length=30),
    q: str | None = Query(default=None, min_length=1, max_length=100),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    owner_id: str = Depends(authenticate),
) -> list[dict[str, Any]]:
    return list_bookmarks(owner_id, tag, q, limit, offset)


@app.get(
    "/v1/bookmarks/{bookmark_id}",
    response_model=BookmarkOutput,
    tags=["Bookmarks"],
    responses={401: {"model": ErrorResponse}, 404: {"model": ErrorResponse}, 429: {"model": ErrorResponse}},
)
def get_one_bookmark(
    bookmark_id: str,
    owner_id: str = Depends(authenticate),
) -> dict[str, Any]:
    bookmark = get_bookmark(owner_id, bookmark_id)
    if bookmark is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "bookmark_not_found", "message": "Bookmark was not found"},
        )
    return bookmark


@app.put(
    "/v1/bookmarks/{bookmark_id}",
    response_model=BookmarkOutput,
    tags=["Bookmarks"],
    responses={401: {"model": ErrorResponse}, 404: {"model": ErrorResponse}, 409: {"model": ErrorResponse}, 422: {"model": ErrorResponse}, 429: {"model": ErrorResponse}},
)
def replace_bookmark(
    bookmark_id: str,
    bookmark: BookmarkInput,
    owner_id: str = Depends(authenticate),
) -> dict[str, Any]:
    try:
        updated = update_bookmark(
            owner_id,
            bookmark_id,
            str(bookmark.url),
            bookmark.title,
            bookmark.tags,
        )
    except DuplicateBookmarkError as exc:
        raise HTTPException(
            status_code=409,
            detail={"code": "duplicate_bookmark", "message": "This URL is already saved"},
        ) from exc
    if updated is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "bookmark_not_found", "message": "Bookmark was not found"},
        )
    return updated


@app.delete(
    "/v1/bookmarks/{bookmark_id}",
    status_code=204,
    tags=["Bookmarks"],
    responses={401: {"model": ErrorResponse}, 404: {"model": ErrorResponse}, 429: {"model": ErrorResponse}},
)
def remove_bookmark(
    bookmark_id: str,
    owner_id: str = Depends(authenticate),
) -> Response:
    deleted = delete_bookmark(owner_id, bookmark_id)
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail={"code": "bookmark_not_found", "message": "Bookmark was not found"},
        )
    return Response(status_code=204)
