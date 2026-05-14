from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

import audit_log as audit
from config import DATA_DIR
from services import approval_center
from utils import read_json, write_json

DICTATION_STATE_FILE = DATA_DIR / "dictation_state.json"
DICTATION_DRAFTS_FILE = DATA_DIR / "dictation_drafts.json"
DICTATION_INSERT_PLANS_FILE = DATA_DIR / "dictation_insert_plans.json"

DEFAULT_HOTKEY = {
    "enabled": False,
    "combo": "Ctrl+Alt+Space",
    "scope": "local_window",
    "registered": False,
    "note": "Global Windows hotkey registration is planned for the next native layer.",
}

DEFAULT_STATE = {
    "active": False,
    "mode": "push_to_talk",
    "mic_default_off": True,
    "current_session_id": None,
    "started_at": None,
    "stopped_at": None,
    "last_transcript": "",
    "last_insert_policy": "clipboard_review",
    "hotkey": DEFAULT_HOTKEY,
    "updated_at": None,
}

ALLOWED_INSERT_METHODS = {"clipboard_review", "manual_copy", "planned_direct_insert"}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _merged_hotkey(value: Any) -> dict[str, Any]:
    hotkey = dict(DEFAULT_HOTKEY)
    if isinstance(value, dict):
        hotkey.update({key: value.get(key) for key in hotkey.keys() if key in value})
    hotkey["enabled"] = bool(hotkey.get("enabled"))
    hotkey["registered"] = bool(hotkey.get("registered"))
    hotkey["combo"] = str(hotkey.get("combo") or DEFAULT_HOTKEY["combo"]).strip() or DEFAULT_HOTKEY["combo"]
    hotkey["scope"] = str(hotkey.get("scope") or "local_window").strip() or "local_window"
    return hotkey


def load_state() -> dict[str, Any]:
    data = read_json(DICTATION_STATE_FILE, None)
    state = dict(DEFAULT_STATE)
    state["hotkey"] = dict(DEFAULT_HOTKEY)
    if isinstance(data, dict):
        state.update(data)
        state["hotkey"] = _merged_hotkey(data.get("hotkey"))
    if not state.get("updated_at"):
        state["updated_at"] = now_iso()
    return state


def save_state(state: dict[str, Any]) -> dict[str, Any]:
    state["hotkey"] = _merged_hotkey(state.get("hotkey"))
    state["updated_at"] = now_iso()
    write_json(DICTATION_STATE_FILE, state)
    return state


def list_drafts(limit: int = 20) -> list[dict[str, Any]]:
    data = read_json(DICTATION_DRAFTS_FILE, [])
    if not isinstance(data, list):
        data = []
    return data[: max(1, min(limit, 100))]


def save_drafts(drafts: list[dict[str, Any]]) -> None:
    write_json(DICTATION_DRAFTS_FILE, drafts[:200])


def list_insert_plans(limit: int = 20) -> list[dict[str, Any]]:
    data = read_json(DICTATION_INSERT_PLANS_FILE, [])
    if not isinstance(data, list):
        data = []
    return data[: max(1, min(limit, 100))]


def save_insert_plans(plans: list[dict[str, Any]]) -> None:
    write_json(DICTATION_INSERT_PLANS_FILE, plans[:200])


def status() -> dict[str, Any]:
    state = load_state()
    plans = list_insert_plans(100)
    return {
        "ok": True,
        "state": state,
        "draft_count": len(list_drafts(100)),
        "insert_plan_count": len(plans),
        "approval_linked_plan_count": len([plan for plan in plans if plan.get("approval_id")]),
        "executed_plan_count": len([plan for plan in plans if plan.get("status") == "clipboard_ready"]),
        "safety": {
            "mic_default_off": True,
            "push_to_talk_required": True,
            "direct_insert_enabled": False,
            "default_insert_policy": "clipboard_review",
            "global_hotkey_registered": False,
            "approval_required_for_direct_insert": True,
            "clipboard_executor_requires_approval": True,
        },
    }


def start_session(source: str = "manual") -> dict[str, Any]:
    state = load_state()
    session_id = str(uuid.uuid4())
    state.update(
        {
            "active": True,
            "mode": "push_to_talk",
            "current_session_id": session_id,
            "started_at": now_iso(),
            "stopped_at": None,
        }
    )
    save_state(state)
    try:
        audit.log_action(
            "DictationStarted",
            agent="voice",
            tool="dictation",
            risk_level="low",
            result="started",
            meta={"source": source, "session_id": session_id, "mic_default_off": True},
        )
    except Exception:
        pass
    return {"ok": True, "state": state}


def stop_session(transcript: str | None = None) -> dict[str, Any]:
    state = load_state()
    transcript_text = str(transcript or "").strip()
    state.update(
        {
            "active": False,
            "stopped_at": now_iso(),
            "last_transcript": transcript_text or state.get("last_transcript") or "",
        }
    )
    save_state(state)
    try:
        audit.log_action(
            "DictationStopped",
            agent="voice",
            tool="dictation",
            risk_level="low",
            result="stopped",
            meta={"session_id": state.get("current_session_id"), "has_transcript": bool(transcript_text)},
        )
    except Exception:
        pass
    return {"ok": True, "state": state}


def update_hotkey(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    payload = payload or {}
    state = load_state()
    hotkey = _merged_hotkey(state.get("hotkey"))
    if "enabled" in payload:
        hotkey["enabled"] = bool(payload.get("enabled"))
    if payload.get("combo") is not None:
        hotkey["combo"] = str(payload.get("combo") or DEFAULT_HOTKEY["combo"]).strip() or DEFAULT_HOTKEY["combo"]
    if payload.get("scope") is not None:
        scope = str(payload.get("scope") or "local_window").strip()
        hotkey["scope"] = scope if scope in {"local_window", "planned_global"} else "local_window"
    hotkey["registered"] = False
    hotkey["note"] = "Saved as a planned hotkey. Native global registration is not enabled in this layer."
    state["hotkey"] = hotkey
    save_state(state)
    try:
        audit.log_action(
            "DictationHotkeyUpdated",
            agent="voice",
            tool="dictation",
            risk_level="low",
            result=hotkey["combo"],
            meta={"enabled": hotkey["enabled"], "scope": hotkey["scope"], "registered": False},
        )
    except Exception:
        pass
    return {"ok": True, "hotkey": hotkey, "state": state}


def create_draft(text: str, source: str = "manual", target: str = "clipboard") -> dict[str, Any]:
    text_value = str(text or "").strip()
    if not text_value:
        return {"ok": False, "error": "text is required"}
    draft = {
        "id": str(uuid.uuid4()),
        "text": text_value,
        "source": source or "manual",
        "target": target or "clipboard",
        "insert_policy": "clipboard_review",
        "status": "draft",
        "created_at": now_iso(),
        "updated_at": now_iso(),
    }
    drafts = list_drafts(200)
    drafts.insert(0, draft)
    save_drafts(drafts)
    state = load_state()
    state["last_transcript"] = text_value
    state["last_insert_policy"] = "clipboard_review"
    save_state(state)
    try:
        audit.log_action(
            "DictationDraftCreated",
            agent="voice",
            tool="dictation",
            risk_level="low",
            result=text_value[:120],
            meta={"draft_id": draft["id"], "source": source, "target": target},
        )
    except Exception:
        pass
    return {"ok": True, "draft": draft, "state": state}


def _find_draft(draft_id: str) -> dict[str, Any] | None:
    for draft in list_drafts(200):
        if draft.get("id") == draft_id:
            return draft
    return None


def _find_plan(plan_id: str) -> dict[str, Any] | None:
    for plan in list_insert_plans(200):
        if plan.get("id") == plan_id:
            return plan
    return None


def _save_plan_update(updated_plan: dict[str, Any]) -> None:
    plans = list_insert_plans(200)
    for index, plan in enumerate(plans):
        if plan.get("id") == updated_plan.get("id"):
            plans[index] = updated_plan
            break
    save_insert_plans(plans)


def create_insert_plan(draft_id: str, target_app: str = "active_app", method: str = "clipboard_review") -> dict[str, Any]:
    method = str(method or "clipboard_review").strip()
    if method not in ALLOWED_INSERT_METHODS:
        method = "clipboard_review"
    draft = _find_draft(draft_id)
    if not draft:
        return {"ok": False, "error": "draft not found"}
    plan = {
        "id": str(uuid.uuid4()),
        "draft_id": draft_id,
        "target_app": str(target_app or "active_app").strip() or "active_app",
        "method": method,
        "status": "planned",
        "requires_confirmation": True,
        "direct_insert_enabled": False,
        "approval_required": method == "planned_direct_insert",
        "approval_id": None,
        "approval_status": None,
        "text_preview": str(draft.get("text") or "")[:240],
        "created_at": now_iso(),
        "updated_at": now_iso(),
    }
    plans = list_insert_plans(200)
    plans.insert(0, plan)
    save_insert_plans(plans)
    try:
        audit.log_action(
            "DictationInsertPlanCreated",
            agent="voice",
            tool="dictation",
            risk_level="medium",
            result=plan["text_preview"],
            meta={"plan_id": plan["id"], "draft_id": draft_id, "target_app": plan["target_app"], "method": method},
        )
    except Exception:
        pass
    return {"ok": True, "plan": plan}


def request_insert_plan_approval(plan_id: str, reason: str = "") -> dict[str, Any]:
    plan = _find_plan(plan_id)
    if not plan:
        return {"ok": False, "error": "insert plan not found"}
    draft = _find_draft(str(plan.get("draft_id") or ""))
    if not draft:
        return {"ok": False, "error": "draft not found"}
    if plan.get("approval_id"):
        approval = approval_center.get_approval(str(plan.get("approval_id")))
        return {"ok": True, "plan": plan, "approval": approval.get("approval"), "already_requested": True}

    approval_result = approval_center.request_approval(
        title="Review dictation insert plan",
        description=(
            "JARVIS wants approval before a dictated text can be inserted into another application. "
            "Direct insertion remains disabled until an approved executor exists."
        ),
        risk_level="medium",
        action_type="dictation.insert_plan",
        payload={
            "plan_id": plan.get("id"),
            "draft_id": plan.get("draft_id"),
            "target_app": plan.get("target_app"),
            "method": plan.get("method"),
            "text_preview": plan.get("text_preview"),
            "full_text_length": len(str(draft.get("text") or "")),
            "direct_insert_enabled": False,
            "reason": reason,
        },
        source="dictation",
    )
    if not approval_result.get("ok"):
        return {"ok": False, "error": approval_result.get("error") or "approval request failed"}
    approval = approval_result.get("approval") or {}
    plan["approval_id"] = approval.get("id")
    plan["approval_status"] = approval.get("status")
    plan["status"] = "awaiting_approval"
    plan["updated_at"] = now_iso()
    _save_plan_update(plan)
    try:
        audit.log_action(
            "DictationInsertPlanApprovalRequested",
            agent="voice",
            tool="dictation",
            risk_level="medium",
            result=plan.get("text_preview") or "",
            meta={"plan_id": plan.get("id"), "approval_id": approval.get("id"), "target_app": plan.get("target_app")},
        )
    except Exception:
        pass
    return {"ok": True, "plan": plan, "approval": approval, "already_requested": False}


def execute_approved_clipboard_plan(plan_id: str) -> dict[str, Any]:
    plan = _find_plan(plan_id)
    if not plan:
        return {"ok": False, "error": "insert plan not found"}
    if not plan.get("approval_id"):
        return {"ok": False, "error": "approval is required before execution"}
    approval_result = approval_center.get_approval(str(plan.get("approval_id")))
    approval = approval_result.get("approval") if approval_result.get("ok") else None
    if not approval or approval.get("status") != "approved":
        return {"ok": False, "error": "approval is not approved", "approval": approval}
    draft = _find_draft(str(plan.get("draft_id") or ""))
    if not draft:
        return {"ok": False, "error": "draft not found"}
    text = str(draft.get("text") or "")
    plan["status"] = "clipboard_ready"
    plan["approval_status"] = "approved"
    plan["executed_method"] = "clipboard_review"
    plan["direct_insert_enabled"] = False
    plan["clipboard_text"] = text
    plan["updated_at"] = now_iso()
    _save_plan_update(plan)
    try:
        audit.log_action(
            "DictationClipboardPlanExecuted",
            agent="voice",
            tool="dictation",
            risk_level="medium",
            result=text[:120],
            meta={"plan_id": plan_id, "approval_id": plan.get("approval_id"), "method": "clipboard_review"},
        )
    except Exception:
        pass
    return {
        "ok": True,
        "plan": plan,
        "draft": draft,
        "clipboard_text": text,
        "execution": {
            "method": "clipboard_review",
            "direct_insert_enabled": False,
            "user_action_required": "Copy clipboard_text on the client and paste it manually into the target app.",
        },
    }


def mark_inserted(draft_id: str, method: str = "clipboard_review") -> dict[str, Any]:
    drafts = list_drafts(200)
    target = None
    for draft in drafts:
        if draft.get("id") == draft_id:
            draft["status"] = "inserted"
            draft["insert_policy"] = method or "clipboard_review"
            draft["updated_at"] = now_iso()
            target = draft
            break
    if not target:
        return {"ok": False, "error": "draft not found"}
    save_drafts(drafts)
    try:
        audit.log_action(
            "DictationInserted",
            agent="voice",
            tool="dictation",
            risk_level="medium",
            result=str(target.get("text") or "")[:120],
            meta={"draft_id": draft_id, "method": method, "requires_review": True},
        )
    except Exception:
        pass
    return {"ok": True, "draft": target}


def clear_drafts() -> dict[str, Any]:
    save_drafts([])
    try:
        audit.log_action("DictationDraftsCleared", agent="voice", tool="dictation", risk_level="low", result="cleared")
    except Exception:
        pass
    return {"ok": True, "drafts": []}
