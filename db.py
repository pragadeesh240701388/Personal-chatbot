# ============================================================
#  db.py — SQLite persistence layer
# ============================================================
#  Tables:
#    sessions  – one row per chat session
#    messages  – one row per message  (FK → sessions)
# ============================================================

import sqlite3
import json
import uuid
from datetime import datetime

from config import DB_PATH


# ── helpers ──────────────────────────────────────────────────

def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    conn.row_factory = sqlite3.Row
    return conn

def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


# ── 1. CREATE DATABASE ────────────────────────────────────────

def create_database() -> None:
    """Create tables and indexes if they don't exist. Safe to call on every start."""
    with _connect() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS sessions (
                id         TEXT PRIMARY KEY,
                title      TEXT NOT NULL DEFAULT 'New Chat',
                model      TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS messages (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id      TEXT    NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
                role            TEXT    NOT NULL,
                content         TEXT    NOT NULL,
                display_content TEXT,
                images_json     TEXT,
                duration_sec    REAL,
                created_at      TEXT    NOT NULL
            );

            CREATE INDEX IF NOT EXISTS idx_messages_session
                ON messages(session_id, id);
        """)


# ── 2. SESSION CRUD ───────────────────────────────────────────

def create_session(title: str = "New Chat", model: str = None) -> str:
    """Insert a new session and return its UUID."""
    sid = str(uuid.uuid4())
    now = _now()
    with _connect() as conn:
        conn.execute(
            "INSERT INTO sessions (id, title, model, created_at, updated_at) VALUES (?,?,?,?,?)",
            (sid, title, model, now, now),
        )
    return sid


def load_all_sessions() -> dict:
    """Return {session_id: {title, model, created, messages:[]}} ordered oldest→newest."""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM sessions ORDER BY updated_at ASC"
        ).fetchall()
    return {
        r["id"]: {
            "title":    r["title"],
            "model":    r["model"],
            "created":  r["created_at"],
            "messages": [],
        }
        for r in rows
    }


def rename_session(session_id: str, new_title: str) -> None:
    with _connect() as conn:
        conn.execute(
            "UPDATE sessions SET title=?, updated_at=? WHERE id=?",
            (new_title, _now(), session_id),
        )


def touch_session(session_id: str, title: str = None, model: str = None) -> None:
    """Update updated_at, and optionally title / model."""
    with _connect() as conn:
        conn.execute(
            "UPDATE sessions SET updated_at=?, title=COALESCE(?,title), model=COALESCE(?,model) WHERE id=?",
            (_now(), title, model, session_id),
        )


def duplicate_session(session_id: str) -> str:
    """Clone a session and all its messages. Returns new session id."""
    with _connect() as conn:
        sess = conn.execute("SELECT * FROM sessions WHERE id=?", (session_id,)).fetchone()
        msgs = conn.execute(
            "SELECT * FROM messages WHERE session_id=? ORDER BY id", (session_id,)
        ).fetchall()

    new_sid = str(uuid.uuid4())
    now     = _now()

    with _connect() as conn:
        conn.execute(
            "INSERT INTO sessions (id, title, model, created_at, updated_at) VALUES (?,?,?,?,?)",
            (new_sid, sess["title"] + " (copy)", sess["model"], now, now),
        )
        for m in msgs:
            conn.execute(
                """INSERT INTO messages
                   (session_id, role, content, display_content, images_json, duration_sec, created_at)
                   VALUES (?,?,?,?,?,?,?)""",
                (new_sid, m["role"], m["content"], m["display_content"],
                 m["images_json"], m["duration_sec"], m["created_at"]),
            )
    return new_sid


# ── 3. DELETE CHAT ────────────────────────────────────────────

def delete_chat(session_id: str) -> None:
    """Permanently delete a session and all its messages (CASCADE)."""
    with _connect() as conn:
        conn.execute("DELETE FROM sessions WHERE id=?", (session_id,))


# ── 4. CLEAR HISTORY ─────────────────────────────────────────

def clear_history(session_id: str) -> None:
    """Delete all messages in a session but keep the session row."""
    with _connect() as conn:
        conn.execute("DELETE FROM messages WHERE session_id=?", (session_id,))
        conn.execute(
            "UPDATE sessions SET updated_at=?, title='New Chat' WHERE id=?",
            (_now(), session_id),
        )


# ── 5. SAVE MESSAGE ───────────────────────────────────────────

def save_message(
    session_id: str,
    role: str,
    content: str,
    display_content: str  = None,
    images: list          = None,
    duration_sec: float   = None,
) -> int:
    """Persist one message. Returns the new row id."""
    now = _now()
    with _connect() as conn:
        cur = conn.execute(
            """INSERT INTO messages
               (session_id, role, content, display_content, images_json, duration_sec, created_at)
               VALUES (?,?,?,?,?,?,?)""",
            (session_id, role, content, display_content,
             json.dumps(images) if images else None, duration_sec, now),
        )
        conn.execute("UPDATE sessions SET updated_at=? WHERE id=?", (now, session_id))
        return cur.lastrowid


# ── 6. LOAD HISTORY ──────────────────────────────────────────

def load_history(session_id: str) -> list:
    """Return all messages for a session as a list of dicts, in order."""
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM messages WHERE session_id=? ORDER BY id", (session_id,)
        ).fetchall()

    messages = []
    for r in rows:
        msg = {
            "role":    r["role"],
            "content": r["content"],
            "time":    r["created_at"][11:16],   # HH:MM
        }
        if r["display_content"]:
            msg["display_content"] = r["display_content"]
        if r["images_json"]:
            msg["images"] = json.loads(r["images_json"])
        if r["duration_sec"] is not None:
            msg["duration"] = r["duration_sec"]
        messages.append(msg)

    return messages


# ── 7. MISC ───────────────────────────────────────────────────

def delete_messages_from(session_id: str, from_index: int) -> None:
    """Delete messages at/after from_index (0-based). Used by regenerate."""
    with _connect() as conn:
        ids = [
            r[0] for r in conn.execute(
                "SELECT id FROM messages WHERE session_id=? ORDER BY id", (session_id,)
            ).fetchall()
        ]
        tail = ids[from_index:]
        if tail:
            conn.execute(
                f"DELETE FROM messages WHERE id IN ({','.join('?'*len(tail))})", tail
            )


def search_sessions(query: str) -> set:
    """Return session IDs whose title or messages match query."""
    q = f"%{query.lower()}%"
    with _connect() as conn:
        title_hits = conn.execute(
            "SELECT id FROM sessions WHERE LOWER(title) LIKE ?", (q,)
        ).fetchall()
        msg_hits = conn.execute(
            "SELECT DISTINCT session_id FROM messages WHERE LOWER(content) LIKE ?", (q,)
        ).fetchall()
    return {r[0] for r in title_hits} | {r[0] for r in msg_hits}