from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from typing import Any

from config import DATA_DIR

DB_PATH = DATA_DIR / "jarvis_runtime.db"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _connect() -> sqlite3.Connection:
    DATA_DIR.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_runbooks() -> None:
    with _connect() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS runbooks (
              id TEXT PRIMARY KEY,
              title TEXT NOT NULL,
              goal TEXT NOT NULL,
              steps_json TEXT NOT NULL DEFAULT '[]',
              workspace_id TEXT NOT NULL DEFAULT 'default',
              created_at TEXT NOT NULL,
              updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS runbook_runs (
              id TEXT PRIMARY KEY,
              runbook_id TEXT NOT NULL,
              status TEXT NOT NULL DEFAULT 'pending',
              steps_json TEXT NOT NULL DEFAULT '[]',
              goal TEXT NOT NULL,
              workspace_id TEXT NOT NULL DEFAULT 'default',
              started_at TEXT NOT NULL,
              finished_at TEXT,
              FOREIGN KEY(runbook_id) REFERENCES runbooks(id) ON DELETE CASCADE
            );
            """
        )


def save_runbook(
    title: str,
    goal: str,
    steps: list,
    workspace_id: str = "default",
) -> dict[str, Any]:
    init_runbooks()
    rb_id = f"rb_{uuid.uuid4().hex}"
    ts = _now_iso()
    with _connect() as db:
        db.execute(
            """
            INSERT INTO runbooks (id, title, goal, steps_json, workspace_id, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (rb_id, title, goal, json.dumps(steps, ensure_ascii=False), workspace_id or "default", ts, ts),
        )
    return get_runbook(rb_id)  # type: ignore[return-value]


def list_runbooks(workspace_id: str | None = None) -> list[dict[str, Any]]:
    init_runbooks()
    with _connect() as db:
        if workspace_id:
            rows = db.execute(
                "SELECT * FROM runbooks WHERE workspace_id = ? ORDER BY created_at DESC",
                (workspace_id,),
            ).fetchall()
        else:
            rows = db.execute("SELECT * FROM runbooks ORDER BY created_at DESC").fetchall()
    return [_runbook_from_row(row) for row in rows]


def get_runbook(runbook_id: str) -> dict[str, Any] | None:
    init_runbooks()
    with _connect() as db:
        row = db.execute("SELECT * FROM runbooks WHERE id = ?", (runbook_id,)).fetchone()
    if not row:
        return None
    return _runbook_from_row(row)


def delete_runbook(runbook_id: str) -> bool:
    init_runbooks()
    with _connect() as db:
        result = db.execute("DELETE FROM runbooks WHERE id = ?", (runbook_id,))
        return result.rowcount > 0


def create_run(
    runbook_id: str,
    steps: list,
    goal: str,
    workspace_id: str = "default",
) -> dict[str, Any]:
    init_runbooks()
    run_id = f"run_{uuid.uuid4().hex}"
    ts = _now_iso()
    with _connect() as db:
        db.execute(
            """
            INSERT INTO runbook_runs (id, runbook_id, status, steps_json, goal, workspace_id, started_at)
            VALUES (?, ?, 'pending', ?, ?, ?, ?)
            """,
            (run_id, runbook_id, json.dumps(steps, ensure_ascii=False), goal, workspace_id or "default", ts),
        )
    return get_run(run_id)  # type: ignore[return-value]


def get_run(run_id: str) -> dict[str, Any] | None:
    init_runbooks()
    with _connect() as db:
        row = db.execute("SELECT * FROM runbook_runs WHERE id = ?", (run_id,)).fetchone()
    if not row:
        return None
    return _run_from_row(row)


def list_runs(runbook_id: str) -> list[dict[str, Any]]:
    init_runbooks()
    with _connect() as db:
        rows = db.execute(
            "SELECT * FROM runbook_runs WHERE runbook_id = ? ORDER BY started_at DESC",
            (runbook_id,),
        ).fetchall()
    return [_run_from_row(row) for row in rows]


def list_recent_runs(workspace_id: str | None = None, limit: int = 10) -> list[dict[str, Any]]:
    init_runbooks()
    with _connect() as db:
        if workspace_id:
            rows = db.execute(
                """
                SELECT * FROM runbook_runs
                WHERE workspace_id = ?
                ORDER BY started_at DESC
                LIMIT ?
                """,
                (workspace_id, max(1, min(limit, 50))),
            ).fetchall()
        else:
            rows = db.execute(
                "SELECT * FROM runbook_runs ORDER BY started_at DESC LIMIT ?",
                (max(1, min(limit, 50)),),
            ).fetchall()
    return [_run_from_row(row) for row in rows]


def update_run(
    run_id: str,
    status: str,
    steps: list,
    finished_at: str | None = None,
) -> None:
    init_runbooks()
    with _connect() as db:
        db.execute(
            """
            UPDATE runbook_runs
            SET status = ?, steps_json = ?, finished_at = ?
            WHERE id = ?
            """,
            (status, json.dumps(steps, ensure_ascii=False), finished_at, run_id),
        )


def _runbook_from_row(row: sqlite3.Row) -> dict[str, Any]:
    try:
        steps = json.loads(row["steps_json"] or "[]")
    except Exception:
        steps = []
    return {
        "id": row["id"],
        "title": row["title"],
        "goal": row["goal"],
        "steps": steps,
        "workspace_id": row["workspace_id"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def _run_from_row(row: sqlite3.Row) -> dict[str, Any]:
    try:
        steps = json.loads(row["steps_json"] or "[]")
    except Exception:
        steps = []
    return {
        "id": row["id"],
        "runbook_id": row["runbook_id"],
        "status": row["status"],
        "steps": steps,
        "goal": row["goal"],
        "workspace_id": row["workspace_id"],
        "started_at": row["started_at"],
        "finished_at": row["finished_at"],
    }
