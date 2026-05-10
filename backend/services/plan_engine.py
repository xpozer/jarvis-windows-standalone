from __future__ import annotations

import uuid
from typing import Any

import audit_log as audit
from fastapi import HTTPException

from services import tool_engine
from services import operator_timeline

MAX_PLAN_STEPS = 8


def normalize_steps(raw_steps: Any) -> list[dict[str, Any]]:
    if not isinstance(raw_steps, list):
        raise HTTPException(400, "steps fehlt")
    if len(raw_steps) > MAX_PLAN_STEPS:
        raise HTTPException(400, f"Ein Plan darf maximal {MAX_PLAN_STEPS} Schritte enthalten")
    out = []
    for index, raw in enumerate(raw_steps, start=1):
        if not isinstance(raw, dict):
            raise HTTPException(400, f"Schritt {index} ist ungueltig")
        tool_id = str(raw.get("tool") or raw.get("tool_id") or "").strip()
        if not tool_id:
            raise HTTPException(400, f"Schritt {index}: tool fehlt")
        out.append(
            {
                "id": str(raw.get("id") or f"step_{index}"),
                "index": index,
                "title": str(raw.get("title") or raw.get("name") or f"Schritt {index}")[:140],
                "tool": tool_id,
                "args": raw.get("args") if isinstance(raw.get("args"), dict) else {},
                "status": "pending",
                "approval_required": False,
            }
        )
    return out


def run_plan(body: dict[str, Any]) -> dict[str, Any]:
    goal = str(body.get("goal") or body.get("query") or "Operator Plan").strip()
    steps = normalize_steps(body.get("steps"))
    plan_id = str(body.get("plan_id") or f"plan_{uuid.uuid4().hex}")
    workspace_id = str(body.get("workspace_id") or "default")
    status = "done"

    _audit("plan_engine_start", plan_id, goal, result=f"{len(steps)} Schritte")
    _timeline(plan_id, "start", goal, "running", workspace_id, detail=f"{len(steps)} Schritte")
    for step in steps:
        step["status"] = "running"
        _timeline(plan_id, "tool", step["title"], "running", workspace_id, source=str(step["tool"]))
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
            _audit("plan_engine_error", plan_id, step["title"], error=str(exc.detail))
            _timeline(plan_id, "error", step["title"], "error", workspace_id, detail=str(exc.detail), source=str(step["tool"]))
            break
        except Exception as exc:
            step["status"] = "error"
            step["error"] = str(exc)
            status = "error"
            _audit("plan_engine_error", plan_id, step["title"], error=str(exc))
            _timeline(plan_id, "error", step["title"], "error", workspace_id, detail=str(exc), source=str(step["tool"]))
            break

        step["result"] = result
        if result.get("requires_approval") or result.get("requires_confirmation"):
            step["status"] = "blocked"
            step["approval_required"] = True
            step["action"] = result.get("action")
            status = "blocked"
            _audit("plan_engine_blocked", plan_id, step["title"], result=str(result.get("tool_id")))
            action = result.get("action") if isinstance(result.get("action"), dict) else {}
            _timeline(
                plan_id,
                "approval",
                step["title"],
                "pending",
                workspace_id,
                detail="Freigabe erforderlich",
                source=f"action:{action.get('id')}" if action.get("id") else str(result.get("tool_id") or step["tool"]),
            )
            break
        step["status"] = "done"
        _audit("plan_engine_step_done", plan_id, step["title"], result=str(result.get("tool_id")))
        _timeline(plan_id, "tool", step["title"], "ok", workspace_id, source=str(result.get("tool_id") or step["tool"]))

    ok = status == "done"
    _audit("plan_engine_done", plan_id, goal, result=status)
    if status in {"done", "error"}:
        _timeline(plan_id, "result" if status == "done" else "error", goal, "done" if status == "done" else "error", workspace_id, detail=status)
    return {
        "ok": ok,
        "plan_id": plan_id,
        "goal": goal,
        "status": status,
        "steps": steps,
        "max_steps": MAX_PLAN_STEPS,
    }


def chat_plan_steps(user_text: str, memory_count: int) -> list[dict[str, Any]]:
    return [
        {
            "id": "plan",
            "index": 1,
            "title": "Plan erstellt",
            "status": "done",
            "detail": "Anfrage, Agent und Sicherheitsrahmen sind festgelegt.",
        },
        {
            "id": "memory",
            "index": 2,
            "title": "Memory geprueft",
            "status": "done",
            "detail": f"{memory_count} relevante Memory-Bloecke gefunden.",
        },
        {
            "id": "answer",
            "index": 3,
            "title": "Antwort vorbereiten",
            "status": "running",
            "detail": user_text[:140],
        },
    ]


def _audit(
    action: str, plan_id: str, message: str, result: str | None = None, error: str | None = None
) -> None:
    try:
        audit.log_action(
            action,
            agent="planner",
            tool=plan_id,
            risk_level="low",
            result=result or message,
            error=error,
        )
    except Exception:
        pass


def _timeline(
    run_id: str,
    kind: str,
    title: str,
    status: str,
    workspace_id: str,
    detail: str = "",
    source: str = "",
) -> None:
    try:
        operator_timeline.add_event(
            run_id,
            {
                "kind": kind,
                "title": title,
                "status": status,
                "workspace_id": workspace_id,
                "detail": detail,
                "source": source,
            },
        )
    except Exception:
        pass
