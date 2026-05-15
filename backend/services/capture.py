from __future__ import annotations

import re
import uuid
from datetime import datetime, timedelta
from typing import Any

from config import DATA_DIR
from utils import log, read_json, write_json

TASKS_FILE = DATA_DIR / "tasks.json"
NOTES_FILE = DATA_DIR / "notes.json"
REMINDERS_FILE = DATA_DIR / "reminders.json"
CAPTURE_LOG_FILE = DATA_DIR / "capture_log.json"

# Simple keyword sets for classification
_TASK_WORDS = {
    "todo",
    "erledigen",
    "machen",
    "aufgabe",
    "task",
    "kaufen",
    "schreiben",
    "anrufen",
    "fertig",
}
_REMINDER_WORDS = {
    "erinnere",
    "remind",
    "nicht vergessen",
    "erinnerung",
    "um ",
    "morgen",
    "heute",
    "nächste woche",
}
_CALENDAR_WORDS = {"termin", "meeting", "treffen", "appointment", "besprechung", "konferenz"}


def _classify(text: str) -> str:
    lower = text.lower()
    if any(w in lower for w in _CALENDAR_WORDS):
        return "calendar"
    if any(w in lower for w in _REMINDER_WORDS):
        return "reminder"
    if any(w in lower for w in _TASK_WORDS):
        return "task"
    return "note"


def _extract_time_hint(text: str) -> str | None:
    """Extract a simple time hint from text like 'morgen', 'um 14 Uhr'."""
    lower = text.lower()
    now = datetime.now()
    if "morgen" in lower:
        return (now + timedelta(days=1)).strftime("%Y-%m-%dT09:00:00")
    if "nächste woche" in lower or "naechste woche" in lower:
        return (now + timedelta(days=7)).strftime("%Y-%m-%dT09:00:00")
    match = re.search(r"um\s+(\d{1,2})(?::(\d{2}))?\s*uhr", lower)
    if match:
        hour = int(match.group(1))
        minute = int(match.group(2) or 0)
        target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if target < now:
            target += timedelta(days=1)
        return target.isoformat()
    return None


def _store_task(text: str) -> dict[str, Any]:
    tasks = read_json(TASKS_FILE, [])
    task = {
        "id": str(uuid.uuid4())[:8],
        "title": text,
        "done": False,
        "created_at": datetime.utcnow().isoformat(),
        "source": "capture",
    }
    tasks.insert(0, task)
    write_json(TASKS_FILE, tasks)
    return task


def _store_note(text: str) -> dict[str, Any]:
    notes = read_json(NOTES_FILE, [])
    note = {
        "id": str(uuid.uuid4())[:8],
        "content": text,
        "created_at": datetime.utcnow().isoformat(),
        "source": "capture",
    }
    notes.insert(0, note)
    write_json(NOTES_FILE, notes)
    return note


def _store_reminder(text: str) -> dict[str, Any]:
    reminders = read_json(REMINDERS_FILE, [])
    time_hint = _extract_time_hint(text)
    reminder = {
        "id": str(uuid.uuid4())[:8],
        "text": text,
        "due": time_hint,
        "done": False,
        "created_at": datetime.utcnow().isoformat(),
        "source": "capture",
    }
    reminders.insert(0, reminder)
    write_json(REMINDERS_FILE, reminders)
    return reminder


def _log_capture(text: str, category: str, result: dict) -> None:
    entries = read_json(CAPTURE_LOG_FILE, [])
    entries.insert(
        0,
        {
            "id": str(uuid.uuid4())[:8],
            "text": text,
            "category": category,
            "result_id": result.get("id"),
            "at": datetime.utcnow().isoformat(),
        },
    )
    write_json(CAPTURE_LOG_FILE, entries[:200])


def capture(text: str, category: str | None = None) -> dict[str, Any]:
    text = text.strip()
    if not text:
        return {"ok": False, "error": "Empty input"}

    cat = category or _classify(text)

    if cat == "task":
        result = _store_task(text)
    elif cat == "reminder":
        result = _store_reminder(text)
    elif cat == "calendar":
        # Calendar: store as task with calendar tag for now
        result = _store_task(f"[Termin] {text}")
        cat = "task"
    else:
        result = _store_note(text)

    _log_capture(text, cat, result)
    log("INFO", "capture.stored", category=cat, id=result.get("id"))
    try:
        from services import embeddings as _emb

        _vec = _emb.embed(text)
        if _vec:
            _emb.upsert(result["id"], cat, text, _vec)
    except Exception:
        pass
    return {"ok": True, "category": cat, "created": result}


def recent_captures(limit: int = 20) -> list[dict]:
    return read_json(CAPTURE_LOG_FILE, [])[:limit]
