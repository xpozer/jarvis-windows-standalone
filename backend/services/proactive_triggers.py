from __future__ import annotations

import json
from datetime import datetime
from typing import Any

import audit_log as audit
from fastapi import HTTPException

from config import DATA_DIR

STATE_FILE = DATA_DIR / "proactive_triggers.json"
MAX_PER_HOUR = 1

TRIGGERS: dict[str, dict[str, Any]] = {
    "reminder_due": {
        "id": "reminder_due",
        "name": "Erinnerung faellig",
        "category": "reminder",
        "description": "Meldet faellige Erinnerungen als HUD-Hinweis.",
        "enabled": True,
    },
    "update_ready": {
        "id": "update_ready",
        "name": "Update bereit",
        "category": "update",
        "description": "Meldet vorbereitete Updates ohne automatische Ausfuehrung.",
        "enabled": True,
    },
    "diagnostic_alert": {
        "id": "diagnostic_alert",
        "name": "Diagnose Hinweis",
        "category": "diagnostic",
        "description": "Meldet auffaellige Diagnosewerte mit Quelle.",
        "enabled": True,
    },
    "task_done": {
        "id": "task_done",
        "name": "Aufgabe erledigt",
        "category": "task",
        "description": "Meldet abgeschlossene Aufgaben oder Workflows.",
        "enabled": True,
    },
}

DEFAULT_SETTINGS = {
    "enabled": True,
    "rate_limit_per_hour": MAX_PER_HOUR,
    "quiet_hours": {"enabled": True, "start": 22, "end": 7},
    "channels": ["hud", "audit", "tray"],
}


def now_iso() -> str:
    return datetime.now().astimezone().isoformat()


def local_hour() -> int:
    return datetime.now().astimezone().hour


def default_state() -> dict[str, Any]:
    return {"settings": DEFAULT_SETTINGS, "notifications": [], "counts": {}}


def read_state() -> dict[str, Any]:
    if not STATE_FILE.exists():
        return default_state()
    try:
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return default_state()
    if not isinstance(data, dict):
        return default_state()
    return {**default_state(), **data, "settings": {**DEFAULT_SETTINGS, **data.get("settings", {})}}


def write_state(state: dict[str, Any]) -> dict[str, Any]:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = STATE_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(STATE_FILE)
    return state


def registry() -> dict[str, Any]:
    state = read_state()
    return {
        "ok": True,
        "triggers": list(TRIGGERS.values()),
        "settings": state["settings"],
        "notifications": state.get("notifications", [])[-20:],
    }


def emit(trigger_id: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    trigger = TRIGGERS.get(trigger_id)
    if not trigger:
        raise HTTPException(400, f"Trigger '{trigger_id}' ist nicht freigegeben")
    if not trigger.get("enabled"):
        return _blocked("disabled")

    state = read_state()
    settings = state["settings"]
    if not settings.get("enabled", True):
        return _blocked("disabled")
    if in_quiet_hours(settings):
        _audit("proactive.trigger.quiet_hours", trigger_id, "Quiet Hours aktiv")
        return _blocked("quiet_hours")
    if is_rate_limited(state, trigger_id):
        _audit("proactive.trigger.rate_limited", trigger_id, "Rate Limit aktiv")
        return _blocked("rate_limited")

    notification = build_notification(trigger, payload or {})
    state.setdefault("notifications", []).append(notification)
    bump_count(state, trigger_id)
    write_state(state)
    _audit("proactive.trigger.emitted", trigger_id, notification["message"])
    return {"ok": True, "status": "emitted", "notification": notification}


def build_notification(trigger: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
    title = str(payload.get("title") or payload.get("summary") or trigger["name"])
    message = str(payload.get("message") or payload.get("summary") or title)
    return {
        "id": f"note_{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
        "trigger_id": trigger["id"],
        "category": trigger["category"],
        "title": title[:140],
        "message": message[:360],
        "source": str(payload.get("source") or trigger["id"]),
        "created_at": now_iso(),
        "requires_action": False,
    }


def in_quiet_hours(settings: dict[str, Any]) -> bool:
    quiet = settings.get("quiet_hours") if isinstance(settings.get("quiet_hours"), dict) else {}
    if not quiet.get("enabled", True):
        return False
    start = int(quiet.get("start", 22))
    end = int(quiet.get("end", 7))
    hour = local_hour()
    if start == end:
        return False
    if start < end:
        return start <= hour < end
    return hour >= start or hour < end


def is_rate_limited(state: dict[str, Any], trigger_id: str) -> bool:
    hour_key = datetime.now().astimezone().strftime("%Y%m%d%H")
    counts = state.setdefault("counts", {})
    key = f"{trigger_id}:{hour_key}"
    return int(counts.get(key) or 0) >= int(
        state["settings"].get("rate_limit_per_hour") or MAX_PER_HOUR
    )


def bump_count(state: dict[str, Any], trigger_id: str) -> None:
    hour_key = datetime.now().astimezone().strftime("%Y%m%d%H")
    counts = state.setdefault("counts", {})
    key = f"{trigger_id}:{hour_key}"
    counts[key] = int(counts.get(key) or 0) + 1


def _blocked(status: str) -> dict[str, Any]:
    return {"ok": False, "status": status, "notification": None}


def _audit(action: str, trigger_id: str, result: str) -> None:
    try:
        audit.log_action(
            action, agent="proactive", tool=trigger_id, risk_level="low", result=result
        )
    except Exception:
        pass
