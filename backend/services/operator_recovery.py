from __future__ import annotations

from typing import Any

from services import operator_timeline


ACTIVE_STATUSES = {"running", "blocked", "error"}


def retry(run_id: str, reason: str = "") -> dict[str, Any]:
    current = _require_run(run_id)
    if current["run"].get("status") != "error":
        raise RuntimeError("Retry ist nur fuer fehlerhafte Runs erlaubt.")
    result = operator_timeline.add_event(
        run_id,
        {
            "kind": "retry",
            "title": "Retry gestartet",
            "detail": reason or "Fehlerhafter Run wird erneut versucht.",
            "status": "running",
            "workspace_id": current["run"].get("workspace_id") or "default",
        },
    )
    return _detail(result)


def resume(run_id: str, reason: str = "") -> dict[str, Any]:
    current = _require_run(run_id)
    if current["run"].get("status") != "blocked":
        raise RuntimeError("Resume ist nur fuer blockierte Runs erlaubt.")
    result = operator_timeline.add_event(
        run_id,
        {
            "kind": "retry",
            "title": "Resume nach Freigabe",
            "detail": reason or "Blockierter Run wird fortgesetzt.",
            "status": "running",
            "workspace_id": current["run"].get("workspace_id") or "default",
        },
    )
    return _detail(result)


def abort(run_id: str, reason: str = "") -> dict[str, Any]:
    current = _require_run(run_id)
    if current["run"].get("status") not in ACTIVE_STATUSES:
        raise RuntimeError("Abort ist nur fuer aktive, blockierte oder fehlerhafte Runs erlaubt.")
    result = operator_timeline.add_event(
        run_id,
        {
            "kind": "error",
            "title": "Abgebrochen",
            "detail": reason or "Run wurde durch den Nutzer abgebrochen.",
            "status": "error",
            "workspace_id": current["run"].get("workspace_id") or "default",
        },
    )
    return _detail(result)


def report(run_id: str) -> dict[str, Any]:
    current = _require_run(run_id)
    run = current["run"]
    events = current["events"]
    lines = [
        "# Operator Run Bericht",
        "",
        f"Run-ID: {run['id']}",
        f"Workspace: {run.get('workspace_id') or 'default'}",
        f"Status: {run.get('status')}",
        f"Gestartet: {run.get('created_at')}",
        f"Aktualisiert: {run.get('updated_at')}",
        "",
        "## Timeline",
        "",
    ]
    for event in events:
        lines.append(f"- [{event.get('status')}] {event.get('kind')}: {event.get('title')}")
        if event.get("detail"):
            lines.append(f"  {event.get('detail')}")
    return {"ok": True, "run": run, "events": events, "report": "\n".join(lines)}


def _detail(result: dict[str, Any]) -> dict[str, Any]:
    detail = operator_timeline.get_run(result["run"]["id"])
    return {"ok": True, "run": detail["run"], "events": detail["events"], "event": result.get("event")}


def _require_run(run_id: str) -> dict[str, Any]:
    current = operator_timeline.get_run(run_id)
    if not current.get("ok"):
        raise ValueError("Run nicht gefunden.")
    return current
