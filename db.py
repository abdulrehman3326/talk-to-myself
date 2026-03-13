"""
SQLite backend for Talk to Yourself.
Uses FLET_APP_STORAGE_DATA for Android compatibility.
"""
import os
import sqlite3
from typing import Optional

# CRITICAL: Android-compatible path for Flet
data_dir = os.getenv("FLET_APP_STORAGE_DATA", os.getcwd())
os.makedirs(data_dir, exist_ok=True)
db_path = os.path.join(data_dir, "app_data.db")

_CONN: Optional[sqlite3.Connection] = None


def get_conn() -> sqlite3.Connection:
    global _CONN
    if _CONN is None:
        _CONN = sqlite3.connect(db_path, check_same_thread=False)
        _CONN.row_factory = sqlite3.Row
    return _CONN


def init_db():
    """Create tables if they don't exist."""
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            color TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id TEXT PRIMARY KEY,
            conversation_id TEXT NOT NULL,
            role TEXT NOT NULL,
            text TEXT NOT NULL,
            time TEXT NOT NULL,
            FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_messages_convo ON messages(conversation_id)")
    conn.commit()


def load_conversations(palette: list) -> list:
    """Load all conversations with their messages from DB."""
    conn = get_conn()
    rows = conn.execute(
        "SELECT id, title, color FROM conversations ORDER BY created_at ASC"
    ).fetchall()
    result = []
    for i, row in enumerate(rows):
        msgs = conn.execute(
            "SELECT id, role, text, time FROM messages WHERE conversation_id = ? ORDER BY rowid ASC",
            (row["id"],),
        ).fetchall()
        result.append({
            "id": row["id"],
            "title": row["title"],
            "color": row["color"] or palette[i % len(palette)],
            "messages": [
                {"id": m["id"], "role": m["role"], "text": m["text"], "time": m["time"]}
                for m in msgs
            ],
        })
    return result


def insert_conversation(convo_id: str, title: str, color: str):
    conn = get_conn()
    conn.execute(
        "INSERT INTO conversations (id, title, color) VALUES (?, ?, ?)",
        (convo_id, title, color),
    )
    conn.commit()


def insert_message(conversation_id: str, msg_id: str, role: str, text: str, time_str: str):
    conn = get_conn()
    conn.execute(
        "INSERT INTO messages (id, conversation_id, role, text, time) VALUES (?, ?, ?, ?, ?)",
        (msg_id, conversation_id, role, text, time_str),
    )
    conn.commit()


def delete_message(msg_id: str):
    conn = get_conn()
    conn.execute("DELETE FROM messages WHERE id = ?", (msg_id,))
    conn.commit()


def delete_conversation(convo_id: str):
    conn = get_conn()
    conn.execute("DELETE FROM messages WHERE conversation_id = ?", (convo_id,))
    conn.execute("DELETE FROM conversations WHERE id = ?", (convo_id,))
    conn.commit()


def clear_messages(conversation_id: str):
    conn = get_conn()
    conn.execute("DELETE FROM messages WHERE conversation_id = ?", (conversation_id,))
    conn.commit()
