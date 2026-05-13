from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

import audit_log as audit
from config import DATA_DIR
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
    return {
        "ok": True,
        "state": state,
        "draft_count": len(list_drafts(100)),
        "insert_plan_count": len(list_insert_plans(100)),
        "safety": {
            "mic_default_off": True,
            "push_to_talk_required": True,
            "direct_insert_enabled": False,
            "default_insert_policy": "clipboard_review",
            "global_hotkey_registered": False,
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
