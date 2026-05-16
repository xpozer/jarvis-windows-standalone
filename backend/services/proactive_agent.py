from __future__ import annotations

import subprocess
import sys
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

from config import DATA_DIR
from utils import log, read_json, write_json

TRIGGERS_FILE = DATA_DIR / "proactive_triggers.json"
NOTIFICATIONS_FILE = DATA_DIR / "proactive_notifications.json"

_DEFAULT_TRIGGERS: list[dict] = [
    {
        "id": "morning-briefing",
        "name": "Morgen-Briefing",
        "type": "time",
        "enabled": True,
        "config": {"hour": 8, "minute": 0},
        "action": "briefing",
        "message": "",
        "risk": "low",
    }
]


def _load_triggers() -> list[dict]:
    data = read_json(TRIGGERS_FILE, [])
    if not data:
        write_json(TRIGGERS_FILE, _DEFAULT_TRIGGERS)
        return list(_DEFAULT_TRIGGERS)
    return data


def _save_triggers(triggers: list[dict]) -> None:
    write_json(TRIGGERS_FILE, triggers)


def _load_notifications() -> list[dict]:
    return read_json(NOTIFICATIONS_FILE, [])


def _save_notifications(notifications: list[dict]) -> None:
    write_json(NOTIFICATIONS_FILE, notifications)


_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def _send_windows_toast(title: str, body: str) -> None:
    if sys.platform != "win32":
        return
    t = title.replace("'", "''")
    b = body.replace("'", "''")
    ps = (
        "[Windows.UI.Notifications.ToastNotificationManager,"
        "Windows.UI.Notifications,ContentType=WindowsRuntime]|Out-Null;"
        "$xml=[Windows.UI.Notifications.ToastNotificationManager]::"
        "GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02);"
        f"$xml.SelectSingleNode('//text[@id=1]').InnerText='{t}';"
        f"$xml.SelectSingleNode('//text[@id=2]').InnerText='{b}';"
        "[Windows.UI.Notifications.ToastNotificationManager]::"
        "CreateToastNotifier('JARVIS').Show("
        "[Windows.UI.Notifications.ToastNotification]::new($xml))"
    )
    try:
        subprocess.Popen(
            [
                "powershell",
                "-NoProfile",
                "-NonInteractive",
                "-WindowStyle",
                "Hidden",
                "-Command",
                ps,
            ],
            creationflags=_NO_WINDOW,
            close_fds=True,
        )
    except Exception:
        pass


def get_triggers() -> list[dict]:
    return _load_triggers()


def add_trigger(trigger: dict) -> dict:
    triggers = _load_triggers()
    trigger.setdefault("id", str(uuid.uuid4())[:8])
    triggers.append(trigger)
    _save_triggers(triggers)
    return trigger


def remove_trigger(trigger_id: str) -> bool:
    triggers = _load_triggers()
    filtered = [t for t in triggers if t["id"] != trigger_id]
    if len(filtered) == len(triggers):
        return False
    _save_triggers(filtered)
    return True


def get_notifications(limit: int = 20) -> list[dict]:
    return _load_notifications()[:limit]


def dismiss_notification(notification_id: str) -> bool:
    notifications = _load_notifications()
    filtered = [n for n in notifications if n["id"] != notification_id]
    if len(filtered) == len(notifications):
        return False
    _save_notifications(filtered)
    return True


def _push_notification(title: str, body: str, action: str = "nudge", risk: str = "low") -> dict:
    notifications = _load_notifications()
    notif: dict[str, Any] = {
        "id": str(uuid.uuid4())[:8],
        "title": title,
        "body": body,
        "action": action,
        "risk": risk,
        "created_at": datetime.utcnow().isoformat(),
    }
    notifications.insert(0, notif)
    _save_notifications(notifications[:50])
    _send_windows_toast(title, body)
    try:
        from services import web_push as _wp
        _wp.send_to_all(title, body, action)
    except Exception:
        pass
    return notif


def fire_trigger(trigger: dict) -> dict | None:
    action = trigger.get("action", "nudge")
    name = trigger.get("name", "Trigger")

    if action == "briefing":
        now = datetime.now()
        try:
            from services.smart_briefing import assemble_briefing

            briefing = assemble_briefing()
            body = briefing.get("summary") or "Bereit."
        except Exception:
            body = "Bereit."
        return _push_notification(
            title=f"Morgen-Briefing — {now.strftime('%A, %d.%m.%Y')}",
            body=body,
            action="briefing",
            risk="low",
        )

    return _push_notification(
        title=name,
        body=trigger.get("message", "Erinnerung"),
        action="nudge",
        risk=trigger.get("risk", "low"),
    )


def _should_fire_time_trigger(trigger: dict) -> bool:
    config = trigger.get("config", {})
    now = datetime.now()
    return now.hour == config.get("hour", 8) and now.minute == config.get("minute", 0)


def evaluate_triggers() -> list[dict]:
    fired: list[dict] = []
    for trigger in _load_triggers():
        if not trigger.get("enabled", True):
            continue
        if trigger.get("type") == "time" and _should_fire_time_trigger(trigger):
            notif = fire_trigger(trigger)
            if notif:
                fired.append(notif)
            log("INFO", "proactive.fired", trigger_id=trigger["id"])
    return fired


import threading as _threading
import time as _time

NUDGE_LOG_FILE = DATA_DIR / "open_loop_radar_log.json"
_MAX_NUDGES_PER_DAY = 3
_RADAR_INTERVAL_SECONDS = 1800  # 30 minutes
_radar_thread: "_threading.Thread | None" = None
_radar_stop = _threading.Event()


def _load_nudge_log() -> list[dict]:
    try:
        data = read_json(NUDGE_LOG_FILE, [])
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _save_nudge_log(log_data: list[dict]) -> None:
    write_json(NUDGE_LOG_FILE, log_data)


def _nudges_today() -> int:
    today = datetime.now().date().isoformat()
    return sum(1 for e in _load_nudge_log() if str(e.get("date") or "").startswith(today))


def _in_quiet_hours() -> bool:
    now = datetime.now()
    hour = now.hour
    # quiet 22:00–08:00
    return hour >= 22 or hour < 8


def _dnd_active() -> bool:
    try:
        from services.focus_mode import get_status
        status = get_status()
        return bool(status.get("dnd") or status.get("active"))
    except Exception:
        return False


def _record_nudge(item_id: str, title: str) -> None:
    nudge_log = _load_nudge_log()
    nudge_log.append({"date": datetime.now().isoformat(), "item_id": item_id, "title": title})
    # keep last 100 entries
    _save_nudge_log(nudge_log[-100:])


def scan_open_loops() -> dict:
    """Scan open loops for items needing a nudge. Returns summary dict."""
    if _in_quiet_hours():
        return {"skipped": "quiet_hours"}
    if _dnd_active():
        return {"skipped": "dnd"}
    if _nudges_today() >= _MAX_NUDGES_PER_DAY:
        return {"skipped": "daily_limit_reached"}

    try:
        from services.open_loops import _load
        items = _load()
    except Exception:
        return {"error": "cannot_load_open_loops"}

    now = datetime.now()
    nudge_candidates = []
    for item in items:
        if item.get("status") not in ("open", "waiting", "blocked"):
            continue
        priority = str(item.get("priority") or "medium")
        due = item.get("due_at") or item.get("due") or ""
        is_overdue = False
        if due:
            try:
                from datetime import datetime as _dt
                due_dt = _dt.fromisoformat(str(due).replace("Z", "+00:00"))
                is_overdue = due_dt.replace(tzinfo=None) < now
            except Exception:
                pass
        if is_overdue or priority in ("critical", "high"):
            nudge_candidates.append(item)

    if not nudge_candidates:
        return {"nudged": 0, "candidates": 0}

    # send at most 1 nudge per scan (nudge, don't nag)
    item = nudge_candidates[0]
    title = str(item.get("title") or item.get("text") or "Offener Punkt")
    priority = str(item.get("priority") or "medium")
    _send_windows_toast(
        f"JARVIS Radar — {priority.upper()}",
        f"Offen: {title}"
    )
    _record_nudge(str(item.get("id") or ""), title)

    return {"nudged": 1, "candidates": len(nudge_candidates), "item": title}


def _radar_loop() -> None:
    # initial delay so startup is not immediately nudged
    _radar_stop.wait(timeout=60)
    while not _radar_stop.is_set():
        try:
            scan_open_loops()
        except Exception:
            pass
        _radar_stop.wait(timeout=_RADAR_INTERVAL_SECONDS)


def start_radar() -> None:
    global _radar_thread
    if _radar_thread and _radar_thread.is_alive():
        return
    _radar_stop.clear()
    _radar_thread = _threading.Thread(target=_radar_loop, daemon=True, name="open-loop-radar")
    _radar_thread.start()


def stop_radar() -> None:
    _radar_stop.set()
