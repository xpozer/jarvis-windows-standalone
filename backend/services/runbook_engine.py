from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import audit_log as audit
from fastapi import HTTPException

from services import tool_engine
from services.plan_engine import normalize_steps
from services.runtime import runbooks as rb_store


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _audit(action: str, run_id: str, message: str, result: str | None = None, error: str | None = None) -> None:
    try:
        audit.log_action(
            action,
            agent="runbook_engine",
            tool=run_id,
            risk_level="low",
            result=result or message,
            error=error,
        )
    except Exception:
        pass


def start_run(runbook_id: str, workspace_id: str | None = None) -> dict[str, Any]:
    runbook = rb_store.get_runbook(runbook_id)
    if not runbook:
        raise HTTPException(404, f"Runbook '{runbook_id}' nicht gefunden")

    raw_steps = runbook.get("steps") or []
    if not raw_steps:
        steps = []
    else:
        try:
            steps = normalize_steps(raw_steps)
        except HTTPException as exc:
            raise HTTPException(400, f"Runbook enthaelt ungueltige Schritte: {exc.detail}") from exc

    goal = runbook["goal"]
    ws_id = workspace_id or runbook.get("workspace_id") or "default"
    run = rb_store.create_run(runbook_id, steps, goal, ws_id)
    run_id = run["id"]

    _audit("runbook_run_start", run_id, goal, result=f"{len(steps)} Schritte")

    status = "done"
    for step in steps:
        step["status"] = "running"
        try:
            result = tool_engine.run(
                {
                    "tool": step["tool"],
                    "args": step["args"],
                    "reason": f"{goal}: {step['title']}",
                }
            )
        except HTTPException as exc:
            step["status"] = "error"
            step["error"] = str(exc.detail)
            status = "error"
            _audit("runbook_step_error", run_id, step["title"], error=str(exc.detail))
            break
        except Exception as exc:
            step["status"] = "error"
            step["error"] = str(exc)
            status = "error"
            _audit("runbook_step_error", run_id, step["title"], error=str(exc))
            break

        step["result"] = result
        if result.get("requires_approval") or result.get("requires_confirmation"):
            step["status"] = "blocked"
            step["approval_required"] = True
            step["action"] = result.get("action")
            status = "blocked"
            _audit("runbook_step_blocked", run_id, step["title"], result=str(result.get("tool_id")))
            break

        step["status"] = "done"
        _audit("runbook_step_done", run_id, step["title"], result=str(result.get("tool_id")))

    finished_at = _now_iso() if status in ("done", "error") else None
    rb_store.update_run(run_id, status, steps, finished_at)
    _audit("runbook_run_done", run_id, goal, result=status)

    updated = rb_store.get_run(run_id)
    return {"ok": True, "run": updated}


def retry_step(run_id: str, step_index: int) -> dict[str, Any]:
    run = rb_store.get_run(run_id)
    if not run:
        raise HTTPException(404, f"Run '{run_id}' nicht gefunden")

    steps = run["steps"]
    idx = step_index - 1
    if idx < 0 or idx >= len(steps):
        raise HTTPException(400, f"Schritt {step_index} existiert nicht")

    step = steps[idx]
    if step.get("status") not in ("error", "blocked"):
        raise HTTPException(400, f"Schritt {step_index} kann nicht wiederholt werden (Status: {step.get('status')})")

    step["status"] = "running"
    step.pop("error", None)
    rb_store.update_run(run_id, "running", steps)

    try:
        result = tool_engine.run(
            {
                "tool": step["tool"],
                "args": step["args"],
                "reason": f"Retry: {step['title']}",
            }
        )
    except HTTPException as exc:
        step["status"] = "error"
        step["error"] = str(exc.detail)
        rb_store.update_run(run_id, "error", steps, _now_iso())
        _audit("runbook_step_retry_error", run_id, step["title"], error=str(exc.detail))
        return {"ok": False, "run": rb_store.get_run(run_id)}
    except Exception as exc:
        step["status"] = "error"
        step["error"] = str(exc)
        rb_store.update_run(run_id, "error", steps, _now_iso())
        _audit("runbook_step_retry_error", run_id, step["title"], error=str(exc))
        return {"ok": False, "run": rb_store.get_run(run_id)}

    step["result"] = result
    if result.get("requires_approval") or result.get("requires_confirmation"):
        step["status"] = "blocked"
        step["approval_required"] = True
        step["action"] = result.get("action")
        rb_store.update_run(run_id, "blocked", steps)
        _audit("runbook_step_retry_blocked", run_id, step["title"])
        return {"ok": True, "run": rb_store.get_run(run_id)}

    step["status"] = "done"
    # Pruefe ob noch weitere fehlerhafte Schritte existieren
    new_status = "error" if any(s.get("status") == "error" for s in steps) else "done"
    finished_at = _now_iso() if new_status == "done" else None
    rb_store.update_run(run_id, new_status, steps, finished_at)
    _audit("runbook_step_retry_done", run_id, step["title"], result=str(result.get("tool_id")))
    return {"ok": True, "run": rb_store.get_run(run_id)}


def skip_step(run_id: str, step_index: int) -> dict[str, Any]:
    run = rb_store.get_run(run_id)
    if not run:
        raise HTTPException(404, f"Run '{run_id}' nicht gefunden")

    steps = run["steps"]
    idx = step_index - 1
    if idx < 0 or idx >= len(steps):
        raise HTTPException(400, f"Schritt {step_index} existiert nicht")

    steps[idx]["status"] = "skipped"
    _audit("runbook_step_skipped", run_id, steps[idx]["title"])

    # Naechsten pending-Schritt weiterfuehren
    all_terminal = all(
        s.get("status") in ("done", "skipped", "error", "blocked") for s in steps
    )
    if all_terminal:
        has_error = any(s.get("status") == "error" for s in steps)
        new_status = "error" if has_error else "done"
        rb_store.update_run(run_id, new_status, steps, _now_iso())
    else:
        rb_store.update_run(run_id, run["status"], steps)

    return {"ok": True, "run": rb_store.get_run(run_id)}


def abort_run(run_id: str) -> dict[str, Any]:
    run = rb_store.get_run(run_id)
    if not run:
        raise HTTPException(404, f"Run '{run_id}' nicht gefunden")

    steps = run["steps"]
    for step in steps:
        if step.get("status") in ("pending", "running", "blocked"):
            step["status"] = "aborted"

    rb_store.update_run(run_id, "aborted", steps, _now_iso())
    _audit("runbook_run_aborted", run_id, run["goal"])
    return {"ok": True, "run": rb_store.get_run(run_id)}


def export_report(run_id: str) -> str:
    run = rb_store.get_run(run_id)
    if not run:
        raise HTTPException(404, f"Run '{run_id}' nicht gefunden")

    lines: list[str] = [
        f"# Runbook-Bericht",
        f"",
        f"**Run-ID:** `{run['id']}`",
        f"**Runbook-ID:** `{run['runbook_id']}`",
        f"**Ziel:** {run['goal']}",
        f"**Status:** `{run['status']}`",
        f"**Gestartet:** {run['started_at']}",
        f"**Abgeschlossen:** {run['finished_at'] or '—'}",
        f"",
        f"## Schritte",
        f"",
    ]

    for step in run.get("steps") or []:
        idx = step.get("index", "?")
        title = step.get("title", "Unbekannt")
        status = step.get("status", "?")
        tool = step.get("tool", "")
        lines.append(f"### Schritt {idx}: {title}")
        lines.append(f"- **Tool:** `{tool}`")
        lines.append(f"- **Status:** `{status}`")
        if step.get("error"):
            lines.append(f"- **Fehler:** {step['error']}")
        if step.get("result"):
            result_str = str(step["result"])[:300]
            lines.append(f"- **Ergebnis:** {result_str}")
        lines.append("")

    return "\n".join(lines)
