from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

import audit_log as audit
from config import DATA_DIR
from utils import read_json, write_json

DICTATION_STATE_FILE = DATA_DIR / "dictation_state.json"
DICTATION_DRAFTS_FILE = DATA_DIR / "dictation_drafts.json"

DEFAULT_STATE = {
    "active": False,
    "mode": "push_to_talk",
    "mic_default_off": True,
    "current_session_id": None,
    "started_at": None,
    "stopped_at": None,
    "last_transcript": "",
    "last_insert_policy": "clipboard_review",
    "updated_at": None,
}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_state() -> dict[str, Any]:
    data = read_json(DICTATION_STATE_FILE, None)
    state = dict(DEFAULT_STATE)
    if isinstance(data, dict):
        state.update(data)
    if not state.get("updated_at"):
        state["updated_at"] = now_iso()
    return state


def save_state(state: dict[str, Any]) -> dict[str, Any]:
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


def status() -> dict[str, Any]:
    state = load_state()
    return {
        "ok": True,
        "state": state,
        "draft_count": len(list_drafts(100)),
        "safety": {
            "mic_default_off": True,
            "push_to_talk_required": True,
            "direct_insert_enabled": False,
            "default_insert_policy": "clipboard_review",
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
