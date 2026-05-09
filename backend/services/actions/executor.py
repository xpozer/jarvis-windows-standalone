from __future__ import annotations

import webbrowser
from typing import Any
from urllib.parse import urlparse

from services import usejarvis_runtime as rt
from services import desktop_control
from services.actions.filesystem import copy_file, make_dir, write_text_file
from services.actions.outlook_tools import create_calendar_event, send_email


def validate_url(url: str) -> tuple[bool, str]:
    clean = (url or "").strip()
    parsed = urlparse(clean)
    if parsed.scheme not in {"http", "https"}:
        return False, "Nur http und https URLs sind erlaubt."
    if not parsed.netloc:
        return False, "URL enthält keinen Host."
    return True, clean


def _finish(action_id: str, result: dict[str, Any]) -> dict[str, Any]:
    rt.mark_action_executed(
        action_id, result, status="executed" if result.get("ok") else "execution_failed"
    )
    return result


def execute_approved_action(action_id: str) -> dict[str, Any]:
    action = rt.get_action_request(action_id)
    if not action:
        return {"ok": False, "error": "not_found"}
    if action.get("status") != "approved":
        return {"ok": False, "error": "not_approved", "status": action.get("status")}

    action_type = str(action.get("action_type") or "")
    payload = action.get("payload") if isinstance(action.get("payload"), dict) else {}

    try:
        if action_type == "browser.open_url":
            ok, value = validate_url(str(payload.get("url") or ""))
            if not ok:
                return _finish(action_id, {"ok": False, "error": value})
            opened = webbrowser.open(value, new=2, autoraise=True)
            return _finish(
                action_id,
                {
                    "ok": bool(opened),
                    "action_type": action_type,
                    "url": value,
                    "opened": bool(opened),
                },
            )

        if action_type == "outlook.email.send":
            return _finish(
                action_id,
                send_email(
                    to=str(payload.get("to") or ""),
                    subject=str(payload.get("subject") or ""),
                    body=str(payload.get("body") or ""),
                    cc=str(payload.get("cc") or ""),
                    save_to_sent_items=bool(
                        payload.get("save_to_sent_items")
                        if "save_to_sent_items" in payload
                        else True
                    ),
                ),
            )

        if action_type == "outlook.calendar.create_event":
            return _finish(
                action_id,
                create_calendar_event(
                    subject=str(payload.get("subject") or ""),
                    start=str(payload.get("start") or ""),
                    end=str(payload.get("end") or ""),
                    body=str(payload.get("body") or ""),
                    location=str(payload.get("location") or ""),
                    attendees=str(payload.get("attendees") or ""),
                    timezone=str(payload.get("timezone") or "Europe/Berlin"),
                ),
            )

        if action_type == "email.create_draft":
            draft = {
                "to": str(payload.get("to") or ""),
                "subject": str(payload.get("subject") or ""),
                "body": str(payload.get("body") or ""),
                "cc": str(payload.get("cc") or ""),
            }
            return _finish(action_id, {"ok": True, "draft": draft, "sent": False})

        if action_type == "calendar.create_draft":
            draft = {
                "title": str(payload.get("title") or ""),
                "start": str(payload.get("start") or ""),
                "end": str(payload.get("end") or ""),
                "notes": str(payload.get("notes") or ""),
                "location": str(payload.get("location") or ""),
            }
            return _finish(action_id, {"ok": True, "draft": draft, "created": False})

        if action_type == "filesystem.make_dir":
            return _finish(action_id, make_dir(str(payload.get("path") or "")))

        if action_type in {"filesystem.write_text_file", "write_text_file"}:
            return _finish(
                action_id,
                write_text_file(
                    str(payload.get("path") or ""),
                    str(payload.get("content") or ""),
                    bool(payload.get("overwrite") or False),
                ),
            )

        if action_type == "filesystem.copy_file":
            return _finish(
                action_id,
                copy_file(
                    str(payload.get("source") or ""),
                    str(payload.get("destination") or ""),
                    bool(payload.get("overwrite") or False),
                ),
            )

        if action_type == "desktop.click":
            return _finish(
                action_id,
                desktop_control.click(
                    int(payload.get("x") or 0),
                    int(payload.get("y") or 0),
                    str(payload.get("button") or "left"),
                ),
            )

        if action_type == "desktop.type_text":
            return _finish(
                action_id,
                desktop_control.type_text(str(payload.get("text") or "")),
            )

        return _finish(
            action_id,
            {"ok": False, "error": "executor_not_implemented", "action_type": action_type},
        )
    except Exception as exc:
        return _finish(
            action_id,
            {
                "ok": False,
                "error": "execution_exception",
                "detail": str(exc),
                "action_type": action_type,
            },
        )
