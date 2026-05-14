from __future__ import annotations

from datetime import datetime
from typing import Any

from config import DATA_DIR
from utils import log, read_json, write_json

BRIEFING_HISTORY_FILE = DATA_DIR / "briefing_history.json"


def _safe(fn, default=None):
    try:
        return fn()
    except Exception:
        return default


def _get_tasks() -> dict[str, Any]:
    tasks = read_json(DATA_DIR / "tasks.json", [])
    today = datetime.now().date().isoformat()
    due_today = [t for t in tasks if not t.get("done") and (t.get("due_date") or "") == today]
    overdue = [t for t in tasks if not t.get("done") and t.get("due_date") and t["due_date"] < today]
    open_total = sum(1 for t in tasks if not t.get("done"))
    return {
        "due_today": [t["title"] for t in due_today[:5]],
        "overdue": [t["title"] for t in overdue[:3]],
        "open_total": open_total,
    }


def _get_reminders() -> list[str]:
    reminders = read_json(DATA_DIR / "reminders.json", [])
    today = datetime.now().date().isoformat()
    now_iso = datetime.now().isoformat()
    due = [
        r.get("text", "")
        for r in reminders
        if not r.get("done") and (r.get("due") or "") <= now_iso
    ]
    return due[:3]


def _get_email_digest() -> dict[str, Any]:
    try:
        import services.email_service as email_svc
        return email_svc.digest(limit=5)
    except Exception:
        return {"count": 0, "messages": [], "note": "Email not configured"}


def _get_follow_ups() -> list[dict]:
    try:
        import services.contacts as contacts_svc
        return contacts_svc.get_follow_ups()[:3]
    except Exception:
        return []


def _get_proactive_notifications() -> list[dict]:
    try:
        from services.proactive_agent import get_notifications
        return get_notifications(limit=3)
    except Exception:
        return []


def _get_open_loops() -> int:
    try:
        open_loops = read_json(DATA_DIR / "open_loops.json", [])
        return sum(1 for l in open_loops if not l.get("closed"))
    except Exception:
        return 0


def _get_focus_today() -> dict[str, Any]:
    try:
        from services.focus_mode import today_summary
        return today_summary()
    except Exception:
        return {}


def assemble_briefing() -> dict[str, Any]:
    now = datetime.now()
    tasks = _safe(_get_tasks, {"due_today": [], "overdue": [], "open_total": 0})
    reminders = _safe(_get_reminders, [])
    email = _safe(_get_email_digest, {"count": 0, "messages": []})
    follow_ups = _safe(_get_follow_ups, [])
    notifications = _safe(_get_proactive_notifications, [])
    open_loops = _safe(_get_open_loops, 0)
    focus = _safe(_get_focus_today, {})

    briefing = {
        "generated_at": now.isoformat(),
        "date": now.strftime("%A, %d.%m.%Y"),
        "greeting": _greeting(now.hour),
        "tasks": tasks,
        "reminders": reminders,
        "email": email,
        "follow_ups": follow_ups,
        "notifications": notifications,
        "open_loops": open_loops,
        "focus_today": focus,
        "summary": _build_summary(tasks, email, follow_ups, open_loops),
    }

    # persist to history
    history = read_json(BRIEFING_HISTORY_FILE, [])
    history.insert(0, briefing)
    write_json(BRIEFING_HISTORY_FILE, history[:30])

    log("INFO", "briefing.assembled", date=briefing["date"])
    return briefing


def _greeting(hour: int) -> str:
    if hour < 12:
        return "Guten Morgen."
    if hour < 18:
        return "Guten Tag."
    return "Guten Abend."


def _build_summary(tasks: dict, email: dict, follow_ups: list, open_loops: int) -> str:
    parts = []
    if tasks.get("overdue"):
        parts.append(f"{len(tasks['overdue'])} überfällige Aufgabe(n)")
    if tasks.get("due_today"):
        parts.append(f"{len(tasks['due_today'])} Aufgabe(n) für heute")
    if email.get("count"):
        parts.append(f"{email['count']} neue E-Mail(s)")
    if follow_ups:
        parts.append(f"{len(follow_ups)} Follow-up(s) fällig")
    if open_loops:
        parts.append(f"{open_loops} offene Schleifen")
    if not parts:
        return "Alles im grünen Bereich."
    return " · ".join(parts) + "."


def get_history(limit: int = 7) -> list[dict]:
    return read_json(BRIEFING_HISTORY_FILE, [])[:limit]
