"""
SQLite storage layer for Hiring Pulse.

Schema is intentionally source-agnostic: every collector (GitHub, Reddit,
YouTube, newsletters) writes into the same `items` table via `upsert_item`,
so the dashboard never has to know where a row came from beyond the
`source` column.
"""

import sqlite3
import json
from contextlib import contextmanager

from config import DB_PATH

SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    id TEXT PRIMARY KEY,              -- stable hash: source + source_id
    source TEXT NOT NULL,             -- github | reddit | youtube | newsletter
    category TEXT NOT NULL,           -- one of config.CATEGORIES keys
    title TEXT NOT NULL,
    description TEXT,
    url TEXT NOT NULL,
    author TEXT,                      -- repo owner / subreddit / channel / publication
    metric_value INTEGER,             -- stars / upvotes / views / claps (raw, source-specific)
    metric_label TEXT,                -- "stars", "upvotes", "views", "reactions"
    quality_score REAL,               -- 0-100, computed by scoring.py
    published_at TEXT,                -- ISO 8601
    collected_at TEXT NOT NULL,       -- ISO 8601, when we pulled it
    tags TEXT,                        -- JSON array of strings
    raw_metadata TEXT                 -- JSON blob of anything source-specific
);

CREATE INDEX IF NOT EXISTS idx_items_category ON items(category);
CREATE INDEX IF NOT EXISTS idx_items_source ON items(source);
CREATE INDEX IF NOT EXISTS idx_items_published ON items(published_at);

CREATE VIRTUAL TABLE IF NOT EXISTS items_fts USING fts5(
    id UNINDEXED, title, description, author, content='items', content_rowid='rowid'
);
"""


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_conn() as conn:
        conn.executescript(SCHEMA)


def upsert_item(item: dict):
    """item must contain all non-generated columns from the schema above.
    tags should be a python list; it gets JSON-encoded here."""
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO items (id, source, category, title, description, url, author,
                                metric_value, metric_label, quality_score, published_at,
                                collected_at, tags, raw_metadata)
            VALUES (:id, :source, :category, :title, :description, :url, :author,
                    :metric_value, :metric_label, :quality_score, :published_at,
                    :collected_at, :tags, :raw_metadata)
            ON CONFLICT(id) DO UPDATE SET
                metric_value=excluded.metric_value,
                quality_score=excluded.quality_score,
                collected_at=excluded.collected_at
            """,
            {**item, "tags": json.dumps(item.get("tags", []))},
        )


def all_items():
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM items ORDER BY published_at DESC").fetchall()
        return [dict(r) for r in rows]


def search_items(query: str):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT items.* FROM items_fts JOIN items ON items.id = items_fts.id "
            "WHERE items_fts MATCH ? ORDER BY rank",
            (query,),
        ).fetchall()
        return [dict(r) for r in rows]
