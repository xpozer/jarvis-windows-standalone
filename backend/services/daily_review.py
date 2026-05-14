from __future__ import annotations

import uuid
from datetime import datetime, timedelta
from typing import Any

from config import DATA_DIR
from utils import log, read_json, write_json

REVIEWS_FILE = DATA_DIR / "daily_reviews.json"


def _safe(fn, default=None):
    try:
        return fn()
    except Exception:
        return default


def _completed_tasks_today() -> list[str]:
    tasks = read_json(DATA_DIR / "tasks.json", [])
    today = datetime.now().date().isoformat()
    return [
        t.get("title", "")
        for t in tasks
        if t.get("done") and (t.get("completed_at") or t.get("updated_at") or "").startswith(today)
    ]


def _open_tasks() -> list[dict]:
    tasks = read_json(DATA_DIR / "tasks.json", [])
    today = datetime.now().date().isoformat()
    return [
        {"title": t.get("title", ""), "due": t.get("due_date")}
        for t in tasks
        if not t.get("done")
    ][:10]


def _open_loops_count() -> int:
    loops = read_json(DATA_DIR / "open_loops.json", [])
    return sum(1 for l in loops if not l.get("closed"))


def _focus_summary() -> dict:
    try:
        from services.focus_mode import today_summary
        return today_summary()
    except Exception:
        return {}


def _captures_today() -> list[str]:
    entries = read_json(DATA_DIR / "capture_log.json", [])
    today = datetime.now().date().isoformat()
    return [e.get("text", "") for e in entries if e.get("at", "").startswith(today)][:10]


def _due_tomorrow() -> list[str]:
    tasks = read_json(DATA_DIR / "tasks.json", [])
    tomorrow = (datetime.now() + timedelta(days=1)).date().isoformat()
    return [t.get("title", "") for t in tasks if not t.get("done") and t.get("due_date") == tomorrow][:5]


def _build_plan(open_tasks: list[dict], due_tomorrow: list[str], open_loops: int) -> list[str]:
    plan = []
    for title in due_tomorrow:
        plan.append(f"Fällig morgen: {title}")
    high_priority = [t for t in open_tasks if t.get("due") and t["due"] <= (datetime.now() + timedelta(days=3)).date().isoformat()]
    for t in high_priority[:3]:
        label = f"Bald fällig: {t['title']}"
        if label not in plan:
            plan.append(label)
    if open_loops > 0:
        plan.append(f"{open_loops} offene Schleifen prüfen")
    if not plan:
        plan.append("Keine dringenden Punkte — guter Tag.")
    return plan


def generate_review(notes: str = "") -> dict[str, Any]:
    now = datetime.now()
    today = now.date().isoformat()

    completed = _safe(_completed_tasks_today, [])
    open_tasks = _safe(_open_tasks, [])
    open_loops = _safe(_open_loops_count, 0)
    focus = _safe(_focus_summary, {})
    captures = _safe(_captures_today, [])
    due_tomorrow = _safe(_due_tomorrow, [])
    plan = _build_plan(open_tasks, due_tomorrow, open_loops)

    review = {
        "id": str(uuid.uuid4())[:8],
        "date": today,
        "generated_at": now.isoformat(),
        "notes": notes,
        "completed_tasks": completed,
        "completed_count": len(completed),
        "open_tasks_count": len(open_tasks),
        "open_tasks": open_tasks[:5],
        "open_loops": open_loops,
        "focus": focus,
        "captures_today": captures,
        "plan_tomorrow": plan,
        "headline": _headline(len(completed), focus),
    }

    history = read_json(REVIEWS_FILE, [])
    # replace today's review if already exists
    history = [r for r in history if r.get("date") != today]
    history.insert(0, review)
    write_json(REVIEWS_FILE, history[:60])

    log("INFO", "daily_review.generated", date=today, completed=len(completed))
    return review


def _headline(completed_count: int, focus: dict) -> str:
    pomodoros = focus.get("pomodoros_completed", 0)
    focus_min = focus.get("total_focus_minutes", 0)
    parts = []
    if completed_count:
        parts.append(f"{completed_count} Aufgabe(n) erledigt")
    if pomodoros:
        parts.append(f"{pomodoros} Pomodoro(s) abgeschlossen")
    if focus_min:
        parts.append(f"{round(focus_min)} min Fokuszeit")
    return " · ".join(parts) if parts else "Tag abgeschlossen."


def get_history(limit: int = 14) -> list[dict]:
    return read_json(REVIEWS_FILE, [])[:limit]


def get_today() -> dict | None:
    today = datetime.now().date().isoformat()
    reviews = read_json(REVIEWS_FILE, [])
    return next((r for r in reviews if r.get("date") == today), None)
