from __future__ import annotations

from typing import Any

from services import context_assembly, open_loops, usejarvis_runtime
from services.runtime.db import connect, init_runtime, row_to_dict


VALID_STATUSES = {"ok", "pending", "warn", "error"}


def feedback(workspace_id: str | None = None, limit: int = 20) -> dict[str, Any]:
    ws = (workspace_id or "").strip() or None
    max_items = max(1, min(int(limit or 20), 60))
    items: list[dict[str, Any]] = []

    items.extend(_context_items(ws))
    items.extend(_pending_actions(ws))
    items.extend(_open_loop_items(ws))
    items.extend(_audit_items(ws))
    items.extend(_run_items(ws))

    items = _dedupe(items)
    items.sort(key=lambda item: str(item.get("created_at") or ""), reverse=True)
    return {
        "ok": True,
        "workspace_id": ws,
        "count": len(items[:max_items]),
        "items": items[:max_items],
    }


def latest(workspace_id: str | None = None, limit: int = 8) -> dict[str, Any]:
    return feedback(workspace_id=workspace_id, limit=limit)


def _context_items(workspace_id: str | None) -> list[dict[str, Any]]:
    bundle = context_assembly.get_last()
    if not bundle:
        return []
    bundle_ws = (bundle.get("workspace_id") or None)
    if workspace_id and bundle_ws != workspace_id:
        return []
    out: list[dict[str, Any]] = []
    for item in bundle.get("items", [])[:12]:
        kind = str(item.get("kind") or "context")
        if kind not in {"entity", "open_loop", "memory_fact", "memory_message", "workspace"}:
            kind = "context"
        title = _title_from_content(str(item.get("content") or ""), kind)
        if not title:
            continue
        out.append(
            _item(
                kind=kind if kind in {"entity", "open_loop"} else "context",
                title=title,
                detail=str(item.get("reason") or item.get("content") or ""),
                status="ok",
                source=str(item.get("source") or "context"),
                workspace_id=bundle_ws,
                created_at=str(item.get("time") or bundle.get("built_at") or ""),
            )
        )
    return out


def _pending_actions(workspace_id: str | None) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for action in usejarvis_runtime.list_action_requests(limit=100):
        if action.get("status") != "pending_approval":
            continue
        payload = action.get("payload") if isinstance(action.get("payload"), dict) else {}
        action_ws = str(payload.get("workspace_id") or "").strip() or None
        if workspace_id and action_ws != workspace_id:
            continue
        out.append(
            _item(
                kind="approval",
                title=str(action.get("summary") or action.get("action_type") or "Freigabe wartet"),
                detail=f"Risiko: {action.get('risk') or 'high'}",
                status="pending",
                source=f"action:{action.get('id')}",
                workspace_id=action_ws,
                created_at=str(action.get("created_at") or ""),
            )
        )
    return out


def _open_loop_items(workspace_id: str | None) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    try:
        loops = open_loops.radar(workspace_id=workspace_id).get("loops", [])
    except Exception:
        loops = []
    for loop in loops[:40]:
        title = str(loop.get("title") or "").strip()
        if not title:
            continue
        priority = str(loop.get("priority") or "medium")
        status = "warn" if priority in {"high", "critical"} or loop.get("status") == "blocked" else "pending"
        out.append(
            _item(
                kind="open_loop",
                title=title,
                detail=str(loop.get("reason") or loop.get("source") or "Offene Schleife"),
                status=status,
                source=f"open_loop:{loop.get('id')}",
                workspace_id=str(loop.get("workspace_id") or "") or None,
                created_at=str(loop.get("updated_at") or loop.get("created_at") or ""),
            )
        )
    return out


def _audit_items(workspace_id: str | None) -> list[dict[str, Any]]:
    init_runtime()
    with connect() as db:
        rows = db.execute("SELECT * FROM audit_events ORDER BY created_at DESC LIMIT 80").fetchall()
    out: list[dict[str, Any]] = []
    for row in rows:
        item = row_to_dict(row)
        payload = item.get("payload") if isinstance(item.get("payload"), dict) else {}
        audit_ws = str(payload.get("workspace_id") or "").strip() or None
        if workspace_id and audit_ws != workspace_id:
            continue
        event_type = str(item.get("event_type") or "")
        risk = str(item.get("risk") or "low")
        has_error = "error" in event_type.lower() or risk in {"high", "critical"}
        if not has_error and "failed" not in event_type.lower():
            continue
        out.append(
            _item(
                kind="error" if "error" in event_type.lower() or "failed" in event_type.lower() else "tool",
                title=str(item.get("summary") or event_type or "Audit Ereignis"),
                detail=f"{item.get('actor') or 'system'}: {event_type}",
                status="error" if risk in {"high", "critical"} or "error" in event_type.lower() else "warn",
                source=f"audit:{item.get('id')}",
                workspace_id=audit_ws,
                created_at=str(item.get("created_at") or ""),
            )
        )
    return out


def _run_items(workspace_id: str | None) -> list[dict[str, Any]]:
    try:
        from services import operator_timeline

        runs = operator_timeline.list_runs(workspace_id=workspace_id, limit=8).get("runs", [])
    except Exception:
        runs = []
    out: list[dict[str, Any]] = []
    for run in runs:
        status = str(run.get("status") or "running")
        out.append(
            _item(
                kind="tool" if status not in {"error"} else "error",
                title=str(run.get("title") or run.get("id") or "Operator Run"),
                detail=f"Run Status: {status}",
                status=_feedback_status(status),
                source=f"run:{run.get('id')}",
                workspace_id=str(run.get("workspace_id") or "") or None,
                created_at=str(run.get("updated_at") or run.get("created_at") or ""),
                run_id=str(run.get("id") or ""),
            )
        )
    return out


def _item(
    *,
    kind: str,
    title: str,
    detail: str,
    status: str,
    source: str,
    workspace_id: str | None,
    created_at: str,
    run_id: str | None = None,
) -> dict[str, Any]:
    return {
        "id": f"{kind}:{source}",
        "kind": kind,
        "title": title[:220],
        "detail": detail[:500],
        "status": status if status in VALID_STATUSES else "ok",
        "source": source,
        "workspace_id": workspace_id,
        "created_at": created_at,
        "run_id": run_id,
    }


def _dedupe(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in items:
        key = str(item.get("id") or item.get("source") or item.get("title"))
        if key in seen:
            continue
        seen.add(key)
        out.append(item)
    return out


def _title_from_content(content: str, kind: str) -> str:
    clean = " ".join(content.split())
    if kind == "entity" and clean.startswith("Entitaet "):
        clean = clean[len("Entitaet ") :]
    if "(" in clean:
        clean = clean.split("(", 1)[0].strip()
    return clean[:120]


def _feedback_status(status: str) -> str:
    if status == "error":
        return "error"
    if status in {"blocked", "running"}:
        return "pending"
    if status == "done":
        return "ok"
    return "warn"
