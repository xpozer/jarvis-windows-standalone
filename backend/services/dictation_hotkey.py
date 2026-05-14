from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import audit_log as audit
from config import DATA_DIR
from utils import read_json, write_json

HOTKEY_STATE_FILE = DATA_DIR / "dictation_hotkey_state.json"

DEFAULT_STATE = {
    "enabled": False,
    "registered": False,
    "runner_active": False,
    "combo": "Ctrl+Alt+Space",
    "mode": "prototype_signal_only",
    "last_event": None,
    "last_error": None,
    "updated_at": None,
    "safety": {
        "direct_insert_enabled": False,
        "approval_required_for_insert": True,
        "clipboard_review_only": True,
    },
}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_state() -> dict[str, Any]:
    data = read_json(HOTKEY_STATE_FILE, {})
    state = dict(DEFAULT_STATE)
    state["safety"] = dict(DEFAULT_STATE["safety"])
    if isinstance(data, dict):
        state.update(data)
        if isinstance(data.get("safety"), dict):
            state["safety"].update(data["safety"])
    state["updated_at"] = state.get("updated_at") or now_iso()
    return state


def save_state(state: dict[str, Any]) -> dict[str, Any]:
    state["updated_at"] = now_iso()
    state["registered"] = bool(state.get("registered"))
    state["runner_active"] = bool(state.get("runner_active"))
    state["enabled"] = bool(state.get("enabled"))
    state["safety"] = {
        "direct_insert_enabled": False,
        "approval_required_for_insert": True,
        "clipboard_review_only": True,
    }
    write_json(HOTKEY_STATE_FILE, state)
    return state


def configure(combo: str | None = None, enabled: bool | None = None) -> dict[str, Any]:
    state = load_state()
    if combo is not None:
        value = str(combo or "").strip()
        if value:
            state["combo"] = value
    if enabled is not None:
        state["enabled"] = bool(enabled)
    state["registered"] = False
    state["mode"] = "prototype_signal_only"
    state["last_error"] = None
    save_state(state)
    try:
        audit.log_action(
            "DictationHotkeyConfigured",
            agent="voice",
            tool="dictation_hotkey",
            risk_level="low",
            result=state["combo"],
            meta={"enabled": state["enabled"], "registered": False, "mode": state["mode"]},
        )
    except Exception:
        pass
    return {"ok": True, "state": state}


def start_runner() -> dict[str, Any]:
    state = load_state()
    state["enabled"] = True
    state["runner_active"] = True
    state["registered"] = False
    state["mode"] = "prototype_signal_only"
    state["last_event"] = {"type": "runner_started", "time": now_iso()}
    state["last_error"] = None
    save_state(state)
    try:
        audit.log_action(
            "DictationHotkeyRunnerStarted",
            agent="voice",
            tool="dictation_hotkey",
            risk_level="low",
            result=state["combo"],
            meta={"registered": False, "mode": state["mode"]},
        )
    except Exception:
        pass
    return {"ok": True, "state": state}


def stop_runner() -> dict[str, Any]:
    state = load_state()
    state["runner_active"] = False
    state["registered"] = False
    state["last_event"] = {"type": "runner_stopped", "time": now_iso()}
    save_state(state)
    try:
        audit.log_action(
            "DictationHotkeyRunnerStopped",
            agent="voice",
            tool="dictation_hotkey",
            risk_level="low",
            result=state["combo"],
            meta={"registered": False},
        )
    except Exception:
        pass
    return {"ok": True, "state": state}


def signal_pressed(source: str = "manual") -> dict[str, Any]:
    state = load_state()
    if not state.get("runner_active"):
        state["last_error"] = "hotkey runner is not active"
        save_state(state)
        return {"ok": False, "error": state["last_error"], "state": state}
    state["last_event"] = {"type": "hotkey_pressed", "source": source, "time": now_iso(), "combo": state.get("combo")}
    save_state(state)
    try:
        audit.log_action(
            "DictationHotkeyPressed",
            agent="voice",
            tool="dictation_hotkey",
            risk_level="low",
            result=state.get("combo") or "",
            meta={"source": source, "mode": state.get("mode")},
        )
    except Exception:
        pass
    return {"ok": True, "state": state, "event": state["last_event"]}


def status() -> dict[str, Any]:
    state = load_state()
    return {
        "ok": True,
        "state": state,
        "message": "Prototype runner stores hotkey intent and signal events. Native OS-level registration is not enabled in this layer.",
    }
