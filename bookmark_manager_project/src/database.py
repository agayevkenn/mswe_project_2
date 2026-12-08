import os
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class DuplicateBookmarkError(Exception):
    pass


def database_path() -> str:
    return os.getenv("DATABASE_PATH", "./data/bookmarks.db")


def connect() -> sqlite3.Connection:
    path = database_path()
    if path != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, timeout=5)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS bookmarks (
            id TEXT PRIMARY KEY,
            owner_id TEXT NOT NULL,
            url TEXT NOT NULL,
            title TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
        CREATE UNIQUE INDEX IF NOT EXISTS uq_bookmarks_owner_url
            ON bookmarks(owner_id, url);
        CREATE INDEX IF NOT EXISTS ix_bookmarks_owner_created
            ON bookmarks(owner_id, created_at);
        CREATE TABLE IF NOT EXISTS bookmark_tags (
            bookmark_id TEXT NOT NULL,
            tag TEXT NOT NULL,
            PRIMARY KEY (bookmark_id, tag),
            FOREIGN KEY (bookmark_id) REFERENCES bookmarks(id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS ix_bookmark_tags_tag
            ON bookmark_tags(tag);
        """
    )
    return connection


@contextmanager
def database_connection():
    connection = connect()
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def serialize_bookmark(connection: sqlite3.Connection, row: sqlite3.Row) -> dict[str, Any]:
    tags = connection.execute(
        "SELECT tag FROM bookmark_tags WHERE bookmark_id = ? ORDER BY tag",
        (row["id"],),
    ).fetchall()
    return {
        "id": row["id"],
        "url": row["url"],
        "title": row["title"],
        "tags": [tag["tag"] for tag in tags],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def create_bookmark(owner_id: str, url: str, title: str, tags: list[str]) -> dict[str, Any]:
    bookmark_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc).isoformat()
    try:
        with database_connection() as connection:
            connection.execute(
                "INSERT INTO bookmarks (id, owner_id, url, title, created_at, updated_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (bookmark_id, owner_id, url, title, now, now),
            )
            connection.executemany(
                "INSERT INTO bookmark_tags (bookmark_id, tag) VALUES (?, ?)",
                [(bookmark_id, tag) for tag in tags],
            )
            row = connection.execute(
                "SELECT * FROM bookmarks WHERE id = ?",
                (bookmark_id,),
            ).fetchone()
            return serialize_bookmark(connection, row)
    except sqlite3.IntegrityError as exc:
        raise DuplicateBookmarkError from exc


def list_bookmarks(
    owner_id: str,
    tag: str | None,
    query: str | None,
    limit: int,
    offset: int,
) -> list[dict[str, Any]]:
    sql = "SELECT b.* FROM bookmarks b WHERE b.owner_id = ?"
    values: list[Any] = [owner_id]
    if tag:
        sql += " AND EXISTS (SELECT 1 FROM bookmark_tags t "
        sql += "WHERE t.bookmark_id = b.id AND t.tag = ?)"
        values.append(tag.strip().lower())
    if query:
        sql += " AND (LOWER(b.title) LIKE LOWER(?) OR LOWER(b.url) LIKE LOWER(?))"
        search_value = f"%{query.strip()}%"
        values.extend([search_value, search_value])
    sql += " ORDER BY b.created_at DESC, b.id ASC LIMIT ? OFFSET ?"
    values.extend([limit, offset])
    with database_connection() as connection:
        rows = connection.execute(sql, values).fetchall()
        return [serialize_bookmark(connection, row) for row in rows]


def get_bookmark(owner_id: str, bookmark_id: str) -> dict[str, Any] | None:
    with database_connection() as connection:
        row = connection.execute(
            "SELECT * FROM bookmarks WHERE id = ? AND owner_id = ?",
            (bookmark_id, owner_id),
        ).fetchone()
        return serialize_bookmark(connection, row) if row else None


def update_bookmark(
    owner_id: str,
    bookmark_id: str,
    url: str,
    title: str,
    tags: list[str],
) -> dict[str, Any] | None:
    now = datetime.now(timezone.utc).isoformat()
    try:
        with database_connection() as connection:
            cursor = connection.execute(
                "UPDATE bookmarks SET url = ?, title = ?, updated_at = ? "
                "WHERE id = ? AND owner_id = ?",
                (url, title, now, bookmark_id, owner_id),
            )
            if cursor.rowcount == 0:
                return None
            connection.execute(
                "DELETE FROM bookmark_tags WHERE bookmark_id = ?",
                (bookmark_id,),
            )
            connection.executemany(
                "INSERT INTO bookmark_tags (bookmark_id, tag) VALUES (?, ?)",
                [(bookmark_id, tag) for tag in tags],
            )
            row = connection.execute(
                "SELECT * FROM bookmarks WHERE id = ? AND owner_id = ?",
                (bookmark_id, owner_id),
            ).fetchone()
            return serialize_bookmark(connection, row)
    except sqlite3.IntegrityError as exc:
        raise DuplicateBookmarkError from exc


def delete_bookmark(owner_id: str, bookmark_id: str) -> bool:
    with database_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM bookmarks WHERE id = ? AND owner_id = ?",
            (bookmark_id, owner_id),
        )
        return cursor.rowcount > 0


def check_database() -> None:
    with database_connection() as connection:
        connection.execute("SELECT 1").fetchone()
