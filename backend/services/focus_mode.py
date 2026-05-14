from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from config import DATA_DIR
from utils import log, read_json, write_json

FOCUS_STATE_FILE = DATA_DIR / "focus_state.json"
FOCUS_LOG_FILE = DATA_DIR / "focus_log.json"

DEFAULT_DURATIONS = {
    "focus": 25,    # minutes
    "short_break": 5,
    "long_break": 15,
}


def _load_state() -> dict[str, Any]:
    return read_json(FOCUS_STATE_FILE, {
        "active": False,
        "dnd": False,
        "session_id": None,
        "mode": "focus",
        "started_at": None,
        "duration_minutes": 25,
        "goal": "",
        "pomodoro_count": 0,
    })


def _save_state(state: dict) -> None:
    write_json(FOCUS_STATE_FILE, state)


def get_status() -> dict[str, Any]:
    state = _load_state()
    elapsed = None
    remaining = None
    if state.get("active") and state.get("started_at"):
        start = datetime.fromisoformat(state["started_at"])
        elapsed_sec = (datetime.utcnow() - start).total_seconds()
        elapsed = int(elapsed_sec // 60)
        remaining = max(0, state["duration_minutes"] - elapsed)
    return {**state, "elapsed_minutes": elapsed, "remaining_minutes": remaining}


def start_session(goal: str = "", mode: str = "focus", duration_minutes: int | None = None) -> dict[str, Any]:
    if mode not in DEFAULT_DURATIONS:
        mode = "focus"
    duration = duration_minutes or DEFAULT_DURATIONS[mode]
    state = _load_state()
    state.update({
        "active": True,
        "dnd": True,
        "session_id": str(uuid.uuid4())[:8],
        "mode": mode,
        "started_at": datetime.utcnow().isoformat(),
        "duration_minutes": duration,
        "goal": goal,
    })
    if mode == "focus":
        state["pomodoro_count"] = state.get("pomodoro_count", 0) + 1
    _save_state(state)
    log("INFO", "focus.start", mode=mode, duration=duration, goal=goal)
    return get_status()


def end_session(accomplishment: str = "") -> dict[str, Any]:
    state = _load_state()
    if not state.get("active"):
        return {"ok": False, "error": "No active session"}

    start = datetime.fromisoformat(state["started_at"]) if state.get("started_at") else datetime.utcnow()
    elapsed_sec = (datetime.utcnow() - start).total_seconds()

    entry = {
        "id": state.get("session_id", str(uuid.uuid4())[:8]),
        "mode": state.get("mode", "focus"),
        "goal": state.get("goal", ""),
        "accomplishment": accomplishment,
        "started_at": state.get("started_at"),
        "ended_at": datetime.utcnow().isoformat(),
        "duration_minutes": state.get("duration_minutes", 25),
        "actual_minutes": round(elapsed_sec / 60, 1),
        "completed": elapsed_sec >= state.get("duration_minutes", 25) * 60 * 0.9,
    }

    log_entries = read_json(FOCUS_LOG_FILE, [])
    log_entries.insert(0, entry)
    write_json(FOCUS_LOG_FILE, log_entries[:100])

    state.update({"active": False, "dnd": False, "session_id": None, "started_at": None, "goal": ""})
    _save_state(state)
    log("INFO", "focus.end", session_id=entry["id"], actual_minutes=entry["actual_minutes"])
    return {"ok": True, "session": entry}


def is_dnd() -> bool:
    return bool(_load_state().get("dnd", False))


def set_dnd(enabled: bool) -> dict[str, Any]:
    state = _load_state()
    state["dnd"] = enabled
    _save_state(state)
    return {"dnd": enabled}


def get_log(limit: int = 20) -> list[dict]:
    return read_json(FOCUS_LOG_FILE, [])[:limit]


def today_summary() -> dict[str, Any]:
    today = datetime.utcnow().date().isoformat()
    entries = [e for e in read_json(FOCUS_LOG_FILE, []) if (e.get("started_at") or "").startswith(today)]
    focus_sessions = [e for e in entries if e.get("mode") == "focus"]
    return {
        "date": today,
        "total_focus_minutes": round(sum(e.get("actual_minutes", 0) for e in focus_sessions), 1),
        "pomodoros_completed": sum(1 for e in focus_sessions if e.get("completed")),
        "sessions": len(entries),
        "accomplishments": [e["accomplishment"] for e in focus_sessions if e.get("accomplishment")],
    }
