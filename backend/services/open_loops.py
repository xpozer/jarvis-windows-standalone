from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config import DATA_DIR
from services import _runtime as core
from services import usejarvis_runtime

OPEN_LOOPS_FILE = DATA_DIR / "open_loops.json"
OPEN_STATUSES = {"open", "waiting", "blocked"}
ALL_STATUSES = {*OPEN_STATUSES, "done", "cancelled"}
PRIORITIES = {"low", "medium", "high", "critical"}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _load() -> list[dict[str, Any]]:
    if not OPEN_LOOPS_FILE.exists():
        return []
    try:
        data = json.loads(OPEN_LOOPS_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _save(items: list[dict[str, Any]]) -> None:
    Path(OPEN_LOOPS_FILE).parent.mkdir(parents=True, exist_ok=True)
    OPEN_LOOPS_FILE.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")


def _normalize_status(value: Any) -> str:
    status = str(value or "open").strip().lower()
    if status not in ALL_STATUSES:
        raise ValueError("Ungueltiger Open-Loop Status.")
    return status


def _normalize_priority(value: Any) -> str:
    priority = str(value or "medium").strip().lower()
    if priority not in PRIORITIES:
        raise ValueError("Ungueltige Open-Loop Prioritaet.")
    return priority


def _summary(items: list[dict[str, Any]]) -> dict[str, Any]:
    open_items = [item for item in items if item.get("status") in OPEN_STATUSES]
    by_priority: dict[str, int] = {key: 0 for key in ["critical", "high", "medium", "low"]}
    by_kind: dict[str, int] = {}
    for item in open_items:
        priority = str(item.get("priority") or "medium")
        kind = str(item.get("kind") or "manual")
        by_priority[priority] = by_priority.get(priority, 0) + 1
        by_kind[kind] = by_kind.get(kind, 0) + 1
    return {
        "open": len(open_items),
        "total": len(items),
        "by_priority": by_priority,
        "by_kind": by_kind,
    }


def _workspace_match(item: dict[str, Any], workspace_id: str | None) -> bool:
    if not workspace_id:
        return True
    return str(item.get("workspace_id") or "") == workspace_id


def list_open_loops(workspace_id: str | None = None, include_closed: bool = False) -> dict[str, Any]:
    items = [item for item in _load() if _workspace_match(item, workspace_id)]
    if not include_closed:
        items = [item for item in items if item.get("status") in OPEN_STATUSES]
    return {"ok": True, "loops": items, "count": len(items), "summary": _summary(items)}


def create_open_loop(body: dict[str, Any]) -> dict[str, Any]:
    title = str(body.get("title") or body.get("text") or "").strip()
    if not title:
        raise ValueError("Open-Loop Titel fehlt.")
    item = {
        "id": str(uuid.uuid4()),
        "kind": str(body.get("kind") or "manual"),
        "title": title[:220],
        "status": _normalize_status(body.get("status") or "open"),
        "priority": _normalize_priority(body.get("priority") or "medium"),
        "due": str(body.get("due") or ""),
        "source": str(body.get("source") or "manual"),
        "reason": str(body.get("reason") or ""),
        "workspace_id": str(body.get("workspace_id") or ""),
        "created_at": now_iso(),
        "updated_at": now_iso(),
    }
    items = _load()
    items.insert(0, item)
    _save(items)
    return item


def update_open_loop(loop_id: str, body: dict[str, Any]) -> dict[str, Any] | None:
    items = _load()
    for item in items:
        if item.get("id") == loop_id:
            if "status" in body:
                item["status"] = _normalize_status(body.get("status"))
            if "priority" in body:
                item["priority"] = _normalize_priority(body.get("priority"))
            if "due" in body:
                item["due"] = str(body.get("due") or "")
            if "source" in body:
                item["source"] = str(body.get("source") or "")
            if "title" in body and str(body.get("title") or "").strip():
                item["title"] = str(body.get("title")).strip()[:220]
            item["updated_at"] = now_iso()
            _save(items)
            return item
    return None


def radar(workspace_id: str | None = None) -> dict[str, Any]:
    loops: list[dict[str, Any]] = list_open_loops(workspace_id=workspace_id)["loops"]
    loops.extend(_task_loops(workspace_id))
    loops.extend(_reminder_loops(workspace_id))
    loops.extend(_pending_action_loops(workspace_id))
    loops = [item for item in loops if _workspace_match(item, workspace_id)]
    return {"ok": True, "loops": loops, "count": len(loops), "summary": _summary(loops)}


def _task_loops(workspace_id: str | None) -> list[dict[str, Any]]:
    items = []
    for task in core.ensure_list_file(core.TASKS_FILE):
        if task.get("done"):
            continue
        item = {
            "id": f"task:{task.get('id')}",
            "kind": "task",
            "title": task.get("text") or "Aufgabe",
            "status": "open",
            "priority": task.get("priority") or "medium",
            "due": task.get("due") or "",
            "source": "tasks",
            "reason": "Offene Aufgabe",
            "workspace_id": str(task.get("workspace_id") or ""),
            "created_at": task.get("created_at") or "",
            "updated_at": task.get("updated_at") or "",
        }
        if _workspace_match(item, workspace_id):
            items.append(item)
    return items


def _reminder_loops(workspace_id: str | None) -> list[dict[str, Any]]:
    items = []
    for reminder in core.ensure_list_file(core.REMINDERS_FILE):
        if reminder.get("done"):
            continue
        item = {
            "id": f"reminder:{reminder.get('id')}",
            "kind": "reminder",
            "title": reminder.get("text") or reminder.get("title") or "Erinnerung",
            "status": "open",
            "priority": reminder.get("priority") or "medium",
            "due": reminder.get("due") or reminder.get("when") or "",
            "source": "reminders",
            "reason": "Aktive Erinnerung",
            "workspace_id": str(reminder.get("workspace_id") or ""),
            "created_at": reminder.get("created_at") or "",
            "updated_at": reminder.get("updated_at") or "",
        }
        if _workspace_match(item, workspace_id):
            items.append(item)
    return items


def _pending_action_loops(workspace_id: str | None) -> list[dict[str, Any]]:
    items = []
    for action in usejarvis_runtime.list_action_requests(limit=100):
        if action.get("status") != "pending_approval":
            continue
        payload = action.get("payload") if isinstance(action.get("payload"), dict) else {}
        item = {
            "id": f"action:{action.get('id')}",
            "kind": "action",
            "title": action.get("summary") or action.get("action_type") or "Freigabe wartet",
            "status": "blocked",
            "priority": "high" if action.get("risk") in {"high", "critical"} else "medium",
            "due": "",
            "source": "authority_gate",
            "reason": "Wartet auf Freigabe",
            "workspace_id": str(payload.get("workspace_id") or ""),
            "created_at": action.get("created_at") or "",
            "updated_at": action.get("updated_at") or "",
        }
        if _workspace_match(item, workspace_id):
            items.append(item)
    return items
