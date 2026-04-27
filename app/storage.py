from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable

DB_PATH = Path("assistant.db")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id TEXT PRIMARY KEY,
                conversation_id TEXT,
                subject TEXT,
                sender TEXT,
                received_at TEXT,
                body TEXT,
                priority_score INTEGER,
                category TEXT,
                needs_reply INTEGER,
                summary TEXT,
                reply_draft TEXT,
                processed_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS run_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                level TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
            """
        )


def has_message(message_id: str) -> bool:
    with get_conn() as conn:
        row = conn.execute("SELECT 1 FROM messages WHERE id = ?", (message_id,)).fetchone()
        return row is not None


def save_message(record: dict) -> None:
    with get_conn() as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO messages (
                id, conversation_id, subject, sender, received_at, body,
                priority_score, category, needs_reply, summary, reply_draft
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record["id"],
                record.get("conversation_id"),
                record.get("subject"),
                record.get("sender"),
                record.get("received_at"),
                record.get("body", ""),
                int(record.get("priority_score", 0)),
                record.get("category", "normal"),
                1 if record.get("needs_reply") else 0,
                record.get("summary", ""),
                record.get("reply_draft", ""),
            ),
        )


def log_event(level: str, message: str) -> None:
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO run_events (level, message) VALUES (?, ?)",
            (level.upper(), message),
        )


def fetch_recent(limit: int = 100) -> Iterable[sqlite3.Row]:
    with get_conn() as conn:
        return conn.execute(
            "SELECT * FROM messages ORDER BY received_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
