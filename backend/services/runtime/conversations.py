from __future__ import annotations

import json
import re
import sqlite3
import uuid
from datetime import datetime, timezone
from typing import Any

from config import DATA_DIR
from services.runtime.audit import audit as _audit

DB_PATH = DATA_DIR / "jarvis_runtime.db"


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def connect() -> sqlite3.Connection:
    DATA_DIR.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_conversations() -> None:
    with connect() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS chat_sessions (
              id TEXT PRIMARY KEY,
              title TEXT NOT NULL,
              agent TEXT,
              model TEXT,
              provider TEXT,
              created_at TEXT NOT NULL,
              updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS chat_messages (
              id TEXT PRIMARY KEY,
              session_id TEXT NOT NULL,
              role TEXT NOT NULL,
              text TEXT NOT NULL,
              meta_json TEXT NOT NULL DEFAULT '{}',
              created_at TEXT NOT NULL,
              FOREIGN KEY(session_id) REFERENCES chat_sessions(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS workspaces (
              id TEXT PRIMARY KEY,
              name TEXT NOT NULL,
              color TEXT,
              icon TEXT,
              ord INTEGER NOT NULL DEFAULT 0,
              built_in INTEGER NOT NULL DEFAULT 0,
              created_at TEXT NOT NULL
            );
            """
        )
        # Idempotent migration: add workspace_id column if missing
        cols = {row["name"] for row in db.execute("PRAGMA table_info(chat_sessions)")}
        if "workspace_id" not in cols:
            db.execute("ALTER TABLE chat_sessions ADD COLUMN workspace_id TEXT NOT NULL DEFAULT 'default'")
            db.execute("UPDATE chat_sessions SET workspace_id = 'default' WHERE workspace_id IS NULL OR workspace_id = ''")
        # Seed default workspaces if table is empty
        existing = db.execute("SELECT COUNT(*) AS n FROM workspaces").fetchone()
        if not existing or existing["n"] == 0:
            ts = now_iso()
            defaults = [
                ("default",  "Allgemein", "#8aa1bd", "•", 0, 1),
                ("arbeit",   "Arbeit",    "#00d4ff", "▣", 1, 1),
                ("sap-vde",  "SAP / VDE", "#ffb800", "⚡", 2, 1),
                ("lernen",   "Lernen",    "#00ff88", "✦", 3, 1),
                ("code",     "Code",      "#b48cff", "❮❯", 4, 1),
                ("privat",   "Privat",    "#ff7a8e", "♥", 5, 1),
                ("system",   "System",    "#5b6b82", "⚙", 6, 1),
            ]
            db.executemany(
                "INSERT INTO workspaces (id, name, color, icon, ord, built_in, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                [(*d, ts) for d in defaults],
            )


def safe_title(text: str) -> str:
    clean = " ".join(text.strip().split())
    return (clean or "Neuer Chat")[:80]


def list_workspaces() -> list[dict[str, Any]]:
    init_conversations()
    with connect() as db:
        rows = db.execute(
            "SELECT id, name, color, icon, ord, built_in, created_at FROM workspaces ORDER BY ord, name"
        ).fetchall()
    return [
        {
            "id": row["id"],
            "name": row["name"],
            "color": row["color"],
            "icon": row["icon"],
            "ord": int(row["ord"]),
            "built_in": bool(row["built_in"]),
            "created_at": row["created_at"],
        }
        for row in rows
    ]


def workspace_exists(workspace_id: str) -> bool:
    if not workspace_id:
        return False
    init_conversations()
    with connect() as db:
        row = db.execute("SELECT 1 FROM workspaces WHERE id = ?", (workspace_id,)).fetchone()
        return row is not None


def ensure_session(
    session_id: str | None,
    title_seed: str,
    *,
    agent: str | None = None,
    model: str | None = None,
    provider: str | None = None,
    workspace_id: str | None = None,
) -> str:
    init_conversations()
    ts = now_iso()
    ws_id = workspace_id if workspace_id and workspace_exists(workspace_id) else "default"
    with connect() as db:
        if session_id:
            found = db.execute(
                "SELECT id FROM chat_sessions WHERE id = ?", (session_id,)
            ).fetchone()
            if found:
                # Update workspace_id only if explicitly given (don't accidentally bump existing sessions)
                if workspace_id and workspace_exists(workspace_id):
                    db.execute(
                        "UPDATE chat_sessions SET workspace_id = ? WHERE id = ?",
                        (workspace_id, session_id),
                    )
                return str(found["id"])
        new_id = session_id or f"chat_{uuid.uuid4().hex}"
        db.execute(
            """
            INSERT INTO chat_sessions (id, title, agent, model, provider, workspace_id, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (new_id, safe_title(title_seed), agent, model, provider, ws_id, ts, ts),
        )
        return new_id


def append_message(
    session_id: str, role: str, text: str, meta: dict[str, Any] | None = None
) -> None:
    init_conversations()
    ts = now_iso()
    with connect() as db:
        db.execute(
            """
            INSERT INTO chat_messages (id, session_id, role, text, meta_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                f"msg_{uuid.uuid4().hex}",
                session_id,
                role,
                text,
                json.dumps(meta or {}, ensure_ascii=False),
                ts,
            ),
        )
        db.execute("UPDATE chat_sessions SET updated_at = ? WHERE id = ?", (ts, session_id))


def append_turn(
    session_id: str | None,
    user_text: str,
    answer: str,
    *,
    agent: str,
    model: str,
    provider: str,
    meta: dict[str, Any],
    workspace_id: str | None = None,
) -> str:
    sid = ensure_session(session_id, user_text, agent=agent, model=model, provider=provider, workspace_id=workspace_id)
    append_message(sid, "operator", user_text)
    append_message(sid, "jarvis", answer, meta)
    with connect() as db:
        db.execute(
            "UPDATE chat_sessions SET agent = ?, model = ?, provider = ?, updated_at = ? WHERE id = ?",
            (agent, model, provider, now_iso(), sid),
        )
    return sid


def _message_from_row(row: sqlite3.Row) -> dict[str, Any]:
    try:
        meta = json.loads(row["meta_json"] or "{}")
    except Exception:
        meta = {}
    item = {
        "id": row["id"],
        "role": row["role"],
        "time": row["created_at"],
        "text": row["text"],
    }
    if meta:
        item["meta"] = meta
    return item


def list_sessions(limit: int = 80, workspace_id: str | None = None) -> list[dict[str, Any]]:
    init_conversations()
    with connect() as db:
        if workspace_id:
            rows = db.execute(
                """
                SELECT s.*,
                       COUNT(m.id) AS message_count,
                       (
                         SELECT text FROM chat_messages
                         WHERE session_id = s.id
                         ORDER BY created_at DESC
                         LIMIT 1
                       ) AS last_message
                  FROM chat_sessions s
                  LEFT JOIN chat_messages m ON m.session_id = s.id
                 WHERE s.workspace_id = ?
                 GROUP BY s.id
                 ORDER BY s.updated_at DESC
                 LIMIT ?
                """,
                (workspace_id, max(1, min(limit, 200))),
            ).fetchall()
        else:
            rows = db.execute(
                """
                SELECT s.*,
                       COUNT(m.id) AS message_count,
                       (
                         SELECT text FROM chat_messages
                         WHERE session_id = s.id
                         ORDER BY created_at DESC
                         LIMIT 1
                       ) AS last_message
                  FROM chat_sessions s
                  LEFT JOIN chat_messages m ON m.session_id = s.id
                 GROUP BY s.id
                 ORDER BY s.updated_at DESC
                 LIMIT ?
                """,
                (max(1, min(limit, 200)),),
            ).fetchall()
    return [dict(row) for row in rows]


def list_sessions_with_messages(
    limit: int = 20, messages_per_session: int = 12, workspace_id: str | None = None
) -> list[dict[str, Any]]:
    sessions = list_sessions(limit=limit, workspace_id=workspace_id)
    out = []
    for session in sessions:
        detail = get_session(str(session["id"]))
        if not detail:
            continue
        messages = detail.get("messages", [])
        detail["messages"] = messages[-max(1, min(messages_per_session, 50)) :]
        out.append(detail)
    return out


def memory_stats() -> dict[str, int]:
    init_conversations()
    with connect() as db:
        sessions = db.execute("SELECT COUNT(*) AS count FROM chat_sessions").fetchone()
        messages = db.execute("SELECT COUNT(*) AS count FROM chat_messages").fetchone()
    return {
        "total_sessions": int(sessions["count"] if sessions else 0),
        "total_messages": int(messages["count"] if messages else 0),
    }


def get_session(session_id: str) -> dict[str, Any] | None:
    init_conversations()
    with connect() as db:
        session = db.execute("SELECT * FROM chat_sessions WHERE id = ?", (session_id,)).fetchone()
        if not session:
            return None
        messages = db.execute(
            "SELECT * FROM chat_messages WHERE session_id = ? ORDER BY created_at ASC",
            (session_id,),
        ).fetchall()
    data = dict(session)
    data["messages"] = [_message_from_row(row) for row in messages]
    data["message_count"] = len(messages)
    return data


def rename_session(session_id: str, title: str) -> dict[str, Any] | None:
    clean_title = safe_title(title)
    init_conversations()
    with connect() as db:
        result = db.execute(
            "UPDATE chat_sessions SET title = ?, updated_at = ? WHERE id = ?",
            (clean_title, now_iso(), session_id),
        )
        if result.rowcount <= 0:
            return None
    return get_session(session_id)


def _tokens(query: str) -> list[str]:
    return [token.casefold() for token in re.findall(r"[\wäöüÄÖÜß]{2,}", query)]


def _snippet(text: str, tokens: list[str], width: int = 220) -> str:
    clean = " ".join(text.split())
    lowered = clean.casefold()
    first = min((lowered.find(token) for token in tokens if token in lowered), default=0)
    start = max(0, first - 70)
    end = min(len(clean), start + width)
    prefix = "..." if start > 0 else ""
    suffix = "..." if end < len(clean) else ""
    return f"{prefix}{clean[start:end]}{suffix}"


def search_messages(query: str, limit: int = 6, workspace_id: str | None = None) -> list[dict[str, Any]]:
    init_conversations()
    terms = _tokens(query)
    if not terms:
        return []
    with connect() as db:
        if workspace_id:
            rows = db.execute(
                """
                SELECT m.id,
                       m.session_id,
                       m.role,
                       m.text,
                       m.created_at,
                       s.title,
                       s.agent,
                       s.model,
                       s.provider,
                       s.workspace_id
                FROM chat_messages m
                JOIN chat_sessions s ON s.id = m.session_id
                WHERE s.workspace_id = ?
                ORDER BY m.created_at DESC
                LIMIT 500
                """,
                (workspace_id,),
            ).fetchall()
        else:
            rows = db.execute(
                """
                SELECT m.id,
                       m.session_id,
                       m.role,
                       m.text,
                       m.created_at,
                       s.title,
                       s.agent,
                       s.model,
                       s.provider,
                       s.workspace_id
                FROM chat_messages m
                JOIN chat_sessions s ON s.id = m.session_id
                ORDER BY m.created_at DESC
                LIMIT 500
                """
            ).fetchall()
    scored = []
    for row in rows:
        text = str(row["text"] or "")
        haystack = text.casefold()
        score = sum(2 if token in haystack else 0 for token in terms)
        score += sum(haystack.count(token) for token in terms)
        if score <= 0:
            continue
        scored.append(
            {
                "source": "conversation",
                "message_id": row["id"],
                "session_id": row["session_id"],
                "session_title": row["title"],
                "role": row["role"],
                "time": row["created_at"],
                "snippet": _snippet(text, terms),
                "score": score,
                "agent": row["agent"],
                "model": row["model"],
                "provider": row["provider"],
                "workspace_id": row["workspace_id"] or "default",
            }
        )
    scored.sort(key=lambda item: (item["score"], item["time"]), reverse=True)
    return scored[: max(1, min(limit, 20))]


def recent_history(session_id: str | None, limit: int = 10) -> list[dict[str, str]]:
    if not session_id:
        return []
    init_conversations()
    with connect() as db:
        rows = db.execute(
            """
            SELECT role, text FROM chat_messages
            WHERE session_id = ?
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (session_id, max(1, min(limit, 30))),
        ).fetchall()
    out = []
    for row in reversed(rows):
        role = "assistant" if row["role"] == "jarvis" else "user"
        out.append({"role": role, "content": row["text"]})
    return out


def delete_session(session_id: str) -> bool:
    init_conversations()
    with connect() as db:
        result = db.execute("DELETE FROM chat_sessions WHERE id = ?", (session_id,))
        deleted = result.rowcount > 0
    if deleted:
        try:
            _audit("conversation", "memory.session.deleted", session_id, "medium", {"session_id": session_id})
        except Exception:
            pass
    return deleted


def delete_message(message_id: str) -> dict[str, str] | None:
    init_conversations()
    session_id = None
    with connect() as db:
        row = db.execute("SELECT session_id FROM chat_messages WHERE id = ?", (message_id,)).fetchone()
        if not row:
            return None
        session_id = str(row["session_id"])
        result = db.execute("DELETE FROM chat_messages WHERE id = ?", (message_id,))
        if result.rowcount <= 0:
            return None
        db.execute("UPDATE chat_sessions SET updated_at = ? WHERE id = ?", (now_iso(), session_id))
    try:
        _audit("conversation", "memory.message.deleted", message_id, "low", {"message_id": message_id, "session_id": session_id})
    except Exception:
        pass
    return {"message_id": message_id, "session_id": session_id}
