"""SQLite persistence for completed document summaries."""

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Generator


DATABASE_PATH = Path(__file__).resolve().parent / "data" / "history.db"


def _connect() -> sqlite3.Connection:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


@contextmanager
def _database() -> Generator[sqlite3.Connection, None, None]:
    connection = _connect()
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_history() -> None:
    """Create the history table when the app starts."""
    with _database() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS summaries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                created_at TEXT NOT NULL,
                summary_length TEXT NOT NULL,
                summary_language TEXT NOT NULL DEFAULT 'English',
                extracted_text TEXT NOT NULL,
                summary TEXT NOT NULL
            )
        """)
        columns = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(summaries)")
        }
        if "summary_language" not in columns:
            connection.execute(
                """
                ALTER TABLE summaries
                ADD COLUMN summary_language TEXT NOT NULL DEFAULT 'English'
                """
            )


def save_history(
    filename: str,
    summary_length: str,
    extracted_text: str,
    summary: str,
    summary_language: str = "English",
) -> None:
    """Persist one successfully generated summary."""
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with _database() as connection:
        connection.execute(
            """
            INSERT INTO summaries (
                filename, created_at, summary_length, summary_language,
                extracted_text, summary
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                filename,
                created_at,
                summary_length,
                summary_language,
                extracted_text,
                summary,
            ),
        )


def get_recent_history(limit: int = 10) -> list[dict[str, str | int]]:
    """Return the newest saved summaries first."""
    if limit < 1:
        raise ValueError("History limit must be at least 1.")

    with _database() as connection:
        rows = connection.execute(
            """
            SELECT id, filename, created_at, summary_length, summary_language,
                   extracted_text, summary
            FROM summaries
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]
