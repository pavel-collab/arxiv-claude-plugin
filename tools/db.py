"""
SQLite schema and helpers for arxiv-claude-plugin.

Status flow: pending_notify → shown
Only non-Other articles are stored (Other is filtered by Claude).
"""

import os
import sqlite3
from pathlib import Path

DB_PATH = Path(os.environ.get("ARXIV_PLUGIN_DB", Path(__file__).parent / "arxiv.db"))

_SCHEMA = """
CREATE TABLE IF NOT EXISTS articles (
    arxiv_id        TEXT PRIMARY KEY,
    title           TEXT NOT NULL,
    link            TEXT NOT NULL,
    author          TEXT,
    pub_date        TEXT,
    summary         TEXT,
    categories      TEXT,
    article_type    TEXT NOT NULL,
    score           INTEGER,
    status          TEXT NOT NULL DEFAULT 'pending_notify',
    saved_at        TEXT NOT NULL DEFAULT (datetime('now')),
    notified_at     TEXT
);

CREATE TABLE IF NOT EXISTS import_log (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    imported_at     TEXT NOT NULL DEFAULT (datetime('now')),
    fetched_count   INTEGER NOT NULL DEFAULT 0,
    saved_count     INTEGER NOT NULL DEFAULT 0
);
"""


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(_SCHEMA)


def upsert_article(
    arxiv_id: str,
    title: str,
    link: str,
    author: str,
    pub_date: str,
    summary: str,
    categories: str,
    article_type: str,
    score: int | None,
) -> bool:
    """Insert or update article. Returns True if newly inserted."""
    with get_conn() as conn:
        existing = conn.execute(
            "SELECT arxiv_id, status FROM articles WHERE arxiv_id = ?", (arxiv_id,)
        ).fetchone()

        if existing:
            conn.execute(
                """UPDATE articles
                   SET title=?, link=?, author=?, pub_date=?, summary=?, categories=?,
                       article_type=?, score=?
                   WHERE arxiv_id=?""",
                (title, link, author, pub_date, summary, categories,
                 article_type, score, arxiv_id),
            )
            return False
        else:
            conn.execute(
                """INSERT INTO articles
                   (arxiv_id, title, link, author, pub_date, summary, categories,
                    article_type, score, status)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending_notify')""",
                (arxiv_id, title, link, author, pub_date, summary, categories,
                 article_type, score),
            )
            return True


def get_pending(limit: int = 10) -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            """SELECT arxiv_id, title, link, author, pub_date, summary,
                      categories, article_type, score
               FROM articles WHERE status = 'pending_notify'
               ORDER BY COALESCE(score, 0) DESC, saved_at DESC
               LIMIT ?""",
            (limit,),
        ).fetchall()
        return [dict(r) for r in rows]


def mark_shown(arxiv_id: str) -> None:
    with get_conn() as conn:
        conn.execute(
            "UPDATE articles SET status='shown', notified_at=datetime('now') WHERE arxiv_id=?",
            (arxiv_id,),
        )


def log_import(fetched_count: int, saved_count: int) -> None:
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO import_log (fetched_count, saved_count) VALUES (?, ?)",
            (fetched_count, saved_count),
        )


def get_last_import() -> dict | None:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT imported_at, fetched_count, saved_count FROM import_log ORDER BY id DESC LIMIT 1"
        ).fetchone()
        return dict(row) if row else None


def get_stats() -> dict:
    with get_conn() as conn:
        total = conn.execute("SELECT COUNT(*) FROM articles").fetchone()[0]
        pending = conn.execute(
            "SELECT COUNT(*) FROM articles WHERE status='pending_notify'"
        ).fetchone()[0]
        shown = conn.execute(
            "SELECT COUNT(*) FROM articles WHERE status='shown'"
        ).fetchone()[0]
        by_type = conn.execute(
            "SELECT article_type, COUNT(*) as cnt FROM articles GROUP BY article_type"
        ).fetchall()
        last_import = get_last_import()

        return {
            "total": total,
            "pending_notify": pending,
            "shown": shown,
            "by_type": {row["article_type"]: row["cnt"] for row in by_type},
            "last_import": last_import,
        }


if __name__ == "__main__":
    init_db()
    print(f"Database initialized at {DB_PATH}")
