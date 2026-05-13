from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

import audit_log as audit
from config import DATA_DIR
from utils import read_json, write_json

APPROVALS_FILE = DATA_DIR / "approval_center.json"

ALLOWED_RISK_LEVELS = {"low", "medium", "high"}
ALLOWED_STATUSES = {"pending", "approved", "denied", "expired"}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_items() -> list[dict[str, Any]]:
    data = read_json(APPROVALS_FILE, [])
    return data if isinstance(data, list) else []


def save_items(items: list[dict[str, Any]]) -> None:
    write_json(APPROVALS_FILE, items[:500])


def normalize_risk(value: str | None) -> str:
    risk = str(value or "medium").strip().lower()
    return risk if risk in ALLOWED_RISK_LEVELS else "medium"


def normalize_status(value: str | None) -> str:
    status = str(value or "pending").strip().lower()
    return status if status in ALLOWED_STATUSES else "pending"


def list_approvals(status: str | None = None, limit: int = 50) -> dict[str, Any]:
    items = load_items()
    status_filter = normalize_status(status) if status else None
    if status_filter:
        items = [item for item in items if item.get("status") == status_filter]
    return {
        "ok": True,
        "items": items[: max(1, min(limit, 200))],
        "count": len(items),
        "pending_count": len([item for item in load_items() if item.get("status") == "pending"]),
    }


def get_approval(approval_id: str) -> dict[str, Any]:
    for item in load_items():
        if item.get("id") == approval_id:
            return {"ok": True, "approval": item}
    return {"ok": False, "error": "approval not found"}


def request_approval(
    title: str,
    description: str = "",
    risk_level: str = "medium",
    action_type: str = "generic",
    payload: dict[str, Any] | None = None,
    source: str = "manual",
) -> dict[str, Any]:
    title_value = str(title or "").strip()
    if not title_value:
        return {"ok": False, "error": "title is required"}
    item = {
        "id": str(uuid.uuid4()),
        "title": title_value,
        "description": str(description or "").strip(),
        "risk_level": normalize_risk(risk_level),
        "action_type": str(action_type or "generic").strip() or "generic",
        "payload": payload if isinstance(payload, dict) else {},
        "source": str(source or "manual").strip() or "manual",
        "status": "pending",
        "decision_reason": None,
        "created_at": now_iso(),
        "updated_at": now_iso(),
        "decided_at": None,
    }
    items = load_items()
    items.insert(0, item)
    save_items(items)
    try:
        audit.log_action(
            "ApprovalRequested",
            agent="approval_center",
            tool="approval_center",
            risk_level=item["risk_level"],
            result=title_value[:160],
            meta={"approval_id": item["id"], "action_type": item["action_type"], "source": item["source"]},
        )
    except Exception:
        pass
    return {"ok": True, "approval": item}


def decide_approval(approval_id: str, decision: str, reason: str = "") -> dict[str, Any]:
    decision_value = str(decision or "").strip().lower()
    if decision_value not in {"approved", "denied"}:
        return {"ok": False, "error": "decision must be approved or denied"}
    items = load_items()
    target = None
    for item in items:
        if item.get("id") == approval_id:
            target = item
            break
    if not target:
        return {"ok": False, "error": "approval not found"}
    if target.get("status") != "pending":
        return {"ok": False, "error": "approval already decided", "approval": target}
    target["status"] = decision_value
    target["decision_reason"] = str(reason or "").strip() or None
    target["updated_at"] = now_iso()
    target["decided_at"] = target["updated_at"]
    save_items(items)
    try:
        audit.log_action(
            "ApprovalAccepted" if decision_value == "approved" else "ApprovalDenied",
            agent="approval_center",
            tool="approval_center",
            risk_level=target.get("risk_level") or "medium",
            result=target.get("title") or approval_id,
            meta={"approval_id": approval_id, "action_type": target.get("action_type"), "reason": target.get("decision_reason")},
        )
    except Exception:
        pass
    return {"ok": True, "approval": target}


def approve(approval_id: str, reason: str = "") -> dict[str, Any]:
    return decide_approval(approval_id, "approved", reason)


def deny(approval_id: str, reason: str = "") -> dict[str, Any]:
    return decide_approval(approval_id, "denied", reason)


def clear_decided() -> dict[str, Any]:
    items = load_items()
    pending = [item for item in items if item.get("status") == "pending"]
    removed = len(items) - len(pending)
    save_items(pending)
    try:
        audit.log_action("ApprovalHistoryCleared", agent="approval_center", tool="approval_center", risk_level="medium", result=str(removed))
    except Exception:
        pass
    return {"ok": True, "removed": removed, "items": pending, "pending_count": len(pending)}


def seed_demo_items() -> dict[str, Any]:
    samples = [
        request_approval(
            title="Copy dictation draft to target app",
            description="Review first insert plan for the active Windows app.",
            risk_level="medium",
            action_type="dictation.insert_plan",
            payload={"target_app": "active_app", "method": "planned_direct_insert"},
            source="demo",
        ),
        request_approval(
            title="Run diagnostic repair suggestion",
            description="DiagCenter wants to apply a safe repair action.",
            risk_level="high",
            action_type="diagnostic.repair",
            payload={"repair_id": "demo-repair"},
            source="demo",
        ),
    ]
    return {"ok": True, "created": [item.get("approval") for item in samples if item.get("ok")]}
