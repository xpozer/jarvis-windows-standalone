from __future__ import annotations

import json
import uuid
from typing import Any

from services.runtime.db import connect, init_runtime, now_iso, row_to_dict

VALID_KINDS = {"start", "context", "plan", "tool", "approval", "retry", "result", "error"}
VALID_STATUSES = {"ok", "pending", "warn", "error", "running", "blocked", "done"}


def add_event(run_id: str, body: dict[str, Any]) -> dict[str, Any]:
    init_runtime()
    clean_run_id = _clean_id(run_id)
    if not clean_run_id:
        raise ValueError("run_id fehlt.")
    kind = _kind(body.get("kind"))
    status = _status(body.get("status"), kind)
    title = str(body.get("title") or kind).strip()[:220]
    if not title:
        raise ValueError("title fehlt.")
    workspace_id = _workspace(body.get("workspace_id"))
    ts = now_iso()
    payload = body.get("payload") if isinstance(body.get("payload"), dict) else {}
    event = {
        "id": f"evt_{uuid.uuid4().hex}",
        "run_id": clean_run_id,
        "kind": kind,
        "title": title,
        "detail": str(body.get("detail") or "")[:1000],
        "status": status,
        "source": str(body.get("source") or "")[:240],
        "payload_json": json.dumps(payload, ensure_ascii=False),
        "workspace_id": workspace_id,
        "created_at": ts,
    }

    with connect() as db:
        run = db.execute("SELECT * FROM operator_runs WHERE id = ?", (clean_run_id,)).fetchone()
        if not run:
            db.execute(
                """
                INSERT INTO operator_runs(id, workspace_id, title, status, created_at, updated_at, finished_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    clean_run_id,
                    workspace_id,
                    title,
                    _run_status(kind, status),
                    ts,
                    ts,
                    _finished_at(kind, status, ts),
                ),
            )
        db.execute(
            """
            INSERT INTO operator_run_events(id, run_id, kind, title, detail, status, source, payload_json, workspace_id, created_at)
            VALUES (:id, :run_id, :kind, :title, :detail, :status, :source, :payload_json, :workspace_id, :created_at)
            """,
            event,
        )
        next_status = _derive_status(clean_run_id, db)
        db.execute(
            "UPDATE operator_runs SET status = ?, workspace_id = ?, updated_at = ?, finished_at = ? WHERE id = ?",
            (
                next_status,
                workspace_id,
                ts,
                _finished_at(kind, status, ts) if next_status in {"done", "error"} else None,
                clean_run_id,
            ),
        )
    return {"ok": True, "run": get_run(clean_run_id)["run"], "event": _event_out(event)}


def list_runs(workspace_id: str | None = None, limit: int = 30) -> dict[str, Any]:
    init_runtime()
    ws = (workspace_id or "").strip()
    max_items = max(1, min(int(limit or 30), 100))
    with connect() as db:
        if ws:
            rows = db.execute(
                "SELECT * FROM operator_runs WHERE workspace_id = ? ORDER BY updated_at DESC LIMIT ?",
                (ws, max_items),
            ).fetchall()
        else:
            rows = db.execute(
                "SELECT * FROM operator_runs ORDER BY updated_at DESC LIMIT ?", (max_items,)
            ).fetchall()
    runs = [row_to_dict(row) for row in rows]
    return {"ok": True, "count": len(runs), "runs": runs}


def get_run(run_id: str) -> dict[str, Any]:
    init_runtime()
    clean_run_id = _clean_id(run_id)
    with connect() as db:
        row = db.execute("SELECT * FROM operator_runs WHERE id = ?", (clean_run_id,)).fetchone()
        if not row:
            return {"ok": False, "error": "not_found"}
        events = db.execute(
            "SELECT * FROM operator_run_events WHERE run_id = ? ORDER BY created_at ASC, rowid ASC",
            (clean_run_id,),
        ).fetchall()
    return {"ok": True, "run": row_to_dict(row), "events": [row_to_dict(event) for event in events]}


def record_feedback(run_id: str, item: dict[str, Any]) -> dict[str, Any]:
    return add_event(
        run_id,
        {
            "kind": _feedback_kind(str(item.get("kind") or "")),
            "title": item.get("title") or item.get("kind") or "Operator Feedback",
            "detail": item.get("detail") or "",
            "status": item.get("status") or "ok",
            "source": item.get("source") or "",
            "workspace_id": item.get("workspace_id") or "default",
            "payload": {"feedback": item},
        },
    )


def _derive_status(run_id: str, db) -> str:
    rows = db.execute(
        "SELECT kind, status FROM operator_run_events WHERE run_id = ? ORDER BY created_at ASC, rowid ASC",
        (run_id,),
    ).fetchall()
    values = [(str(row["kind"]), str(row["status"])) for row in rows]
    if values:
        last_kind, last_status = values[-1]
        if last_kind == "retry" and last_status == "running":
            return "running"
        if last_kind == "result" or last_status == "done":
            return "done"
        if last_kind == "error" or last_status == "error":
            return "error"
        if last_kind == "approval" or last_status in {"pending", "blocked"}:
            return "blocked"
    if any(kind == "error" or status == "error" for kind, status in values):
        return "error"
    if any(kind == "approval" or status in {"pending", "blocked"} for kind, status in values):
        return "blocked"
    if any(kind == "result" or status == "done" for kind, status in values):
        return "done"
    return "running"


def _run_status(kind: str, status: str) -> str:
    if kind == "error" or status == "error":
        return "error"
    if kind == "approval" or status in {"pending", "blocked"}:
        return "blocked"
    if kind == "result" or status == "done":
        return "done"
    return "running"


def _finished_at(kind: str, status: str, ts: str) -> str | None:
    return ts if _run_status(kind, status) in {"done", "error"} else None


def _event_out(event: dict[str, Any]) -> dict[str, Any]:
    out = dict(event)
    out["payload"] = json.loads(str(out.pop("payload_json", "{}") or "{}"))
    return out


def _feedback_kind(kind: str) -> str:
    if kind == "approval":
        return "approval"
    if kind == "error":
        return "error"
    if kind == "tool":
        return "tool"
    if kind in {"context", "entity", "open_loop"}:
        return "context"
    return "plan"


def _kind(value: Any) -> str:
    kind = str(value or "plan").strip().lower()
    return kind if kind in VALID_KINDS else "plan"


def _status(value: Any, kind: str) -> str:
    status = str(value or "").strip().lower()
    if not status:
        if kind == "start":
            return "running"
        if kind == "approval":
            return "pending"
        if kind == "result":
            return "done"
        if kind == "error":
            return "error"
        return "ok"
    return status if status in VALID_STATUSES else "ok"


def _workspace(value: Any) -> str:
    return str(value or "default").strip() or "default"


def _clean_id(value: str) -> str:
    return str(value or "").strip()[:120]
