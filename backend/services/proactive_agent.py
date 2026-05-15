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
