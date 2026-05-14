from __future__ import annotations

import re
from typing import Any, Literal

import audit_log as audit
from fastapi import HTTPException

from services import runbook_engine
from services.runtime import runbooks as rb_store

Intent = Literal["start", "status", "abort", "retry", "skip", "unknown"]


def handle_command(text: str, workspace_id: str | None = None) -> dict[str, Any]:
    clean = " ".join((text or "").strip().split())
    ws = (workspace_id or "default").strip() or "default"
    intent = detect_intent(clean)
    if intent == "unknown":
        return {"ok": True, "handled": False, "intent": "unknown", "spoken": ""}

    if intent == "start":
        return _start_runbook(clean, ws)
    if intent == "status":
        return _status(ws)
    if intent == "abort":
        return _abort(ws)
    if intent == "retry":
        return _step_action(clean, ws, action="retry")
    if intent == "skip":
        return _step_action(clean, ws, action="skip")
    return {"ok": True, "handled": False, "intent": intent, "spoken": ""}


def detect_intent(text: str) -> Intent:
    lower = text.casefold()
    if "runbook" not in lower and "plan" not in lower:
        return "unknown"
    if any(token in lower for token in ["starte", "start", "ausführen", "ausfuehren", "laufen lassen"]):
        return "start"
    if any(token in lower for token in ["status", "stand", "läuft", "laeuft", "fortschritt"]):
        return "status"
    if any(token in lower for token in ["pause", "pausiere", "stop", "stopp", "abbruch", "abbrechen", "halte an"]):
        return "abort"
    if any(token in lower for token in ["wiederhole", "retry", "nochmal"]):
        return "retry"
    if any(token in lower for token in ["überspringe", "ueberspringe", "skip"]):
        return "skip"
    return "unknown"


def _start_runbook(text: str, workspace_id: str) -> dict[str, Any]:
    runbook = _match_runbook(text, workspace_id)
    if not runbook:
        raise HTTPException(404, "Kein passendes Runbook gefunden")
    result = runbook_engine.start_run(runbook["id"], workspace_id)
    run = result.get("run")
    spoken = _spoken_status(run, prefix=f"Runbook {runbook['title']} gestartet.")
    _audit("voice.runbook.start", spoken, workspace_id, {"runbook_id": runbook["id"], "run_id": run.get("id") if run else None})
    return {"ok": True, "handled": True, "intent": "start", "runbook": runbook, "run": run, "spoken": spoken}


def _status(workspace_id: str) -> dict[str, Any]:
    run = _latest_run(workspace_id)
    if not run:
        spoken = "Kein aktueller Runbook-Lauf gefunden."
        return {"ok": True, "handled": True, "intent": "status", "run": None, "spoken": spoken}
    spoken = _spoken_status(run, prefix="Runbook Status.")
    _audit("voice.runbook.status", spoken, workspace_id, {"run_id": run["id"]})
    return {"ok": True, "handled": True, "intent": "status", "run": run, "spoken": spoken}


def _abort(workspace_id: str) -> dict[str, Any]:
    run = _latest_run(workspace_id)
    if not run:
        spoken = "Kein aktueller Runbook-Lauf zum Anhalten gefunden."
        return {"ok": True, "handled": True, "intent": "abort", "run": None, "spoken": spoken}
    result = runbook_engine.abort_run(run["id"])
    updated = result.get("run")
    spoken = _spoken_status(updated, prefix="Runbook angehalten.")
    _audit("voice.runbook.abort", spoken, workspace_id, {"run_id": run["id"]})
    return {"ok": True, "handled": True, "intent": "abort", "run": updated, "spoken": spoken}


def _step_action(text: str, workspace_id: str, *, action: Literal["retry", "skip"]) -> dict[str, Any]:
    run = _latest_run(workspace_id)
    if not run:
        spoken = "Kein aktueller Runbook-Lauf gefunden."
        return {"ok": True, "handled": True, "intent": action, "run": None, "spoken": spoken}
    step_index = _extract_step_index(text)
    result = runbook_engine.retry_step(run["id"], step_index) if action == "retry" else runbook_engine.skip_step(run["id"], step_index)
    updated = result.get("run")
    verb = "wiederholt" if action == "retry" else "uebersprungen"
    spoken = _spoken_status(updated, prefix=f"Schritt {step_index} {verb}.")
    _audit(f"voice.runbook.{action}", spoken, workspace_id, {"run_id": run["id"], "step_index": step_index})
    return {"ok": True, "handled": True, "intent": action, "run": updated, "step_index": step_index, "spoken": spoken}


def _match_runbook(text: str, workspace_id: str) -> dict[str, Any] | None:
    lower = text.casefold()
    runbooks = rb_store.list_runbooks(workspace_id) or rb_store.list_runbooks(None)
    if not runbooks:
        return None
    ranked: list[tuple[int, dict[str, Any]]] = []
    for runbook in runbooks:
        title = str(runbook.get("title") or "")
        goal = str(runbook.get("goal") or "")
        score = 0
        for token in _tokens(title):
            if token in lower:
                score += 3
        for token in _tokens(goal):
            if token in lower:
                score += 1
        if title.casefold() in lower:
            score += 10
        if score > 0:
            ranked.append((score, runbook))
    ranked.sort(key=lambda item: item[0], reverse=True)
    return ranked[0][1] if ranked else runbooks[0]


def _latest_run(workspace_id: str) -> dict[str, Any] | None:
    runs = rb_store.list_recent_runs(workspace_id=workspace_id, limit=1)
    return runs[0] if runs else None


def _extract_step_index(text: str) -> int:
    match = re.search(r"(?:schritt|step)\s+(\d+)", text.casefold())
    if match:
        return max(1, int(match.group(1)))
    return 1


def _tokens(text: str) -> list[str]:
    return [token.casefold() for token in re.findall(r"[\wäöüÄÖÜß]{3,}", text or "")]


def _spoken_status(run: dict[str, Any] | None, prefix: str) -> str:
    if not run:
        return prefix
    steps = run.get("steps") or []
    done = sum(1 for step in steps if step.get("status") == "done")
    blocked = sum(1 for step in steps if step.get("status") == "blocked")
    errors = sum(1 for step in steps if step.get("status") == "error")
    return (
        f"{prefix} Status {run.get('status')}. "
        f"{done} von {len(steps)} Schritten erledigt"
        + (f", {blocked} blockiert" if blocked else "")
        + (f", {errors} fehlerhaft" if errors else "")
        + "."
    )


def _audit(action: str, result: str, workspace_id: str, payload: dict[str, Any]) -> None:
    try:
        audit.log_action(
            action=action,
            agent="voice",
            tool="runbook_voice_control",
            risk_level="low",
            result=result,
            metadata={"workspace_id": workspace_id, **payload},
        )
    except TypeError:
        try:
            audit.log_action(
                action=action,
                agent="voice",
                tool="runbook_voice_control",
                risk_level="low",
                result=result,
            )
        except Exception:
            pass
    except Exception:
        pass
