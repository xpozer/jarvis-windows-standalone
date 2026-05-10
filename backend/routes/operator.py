from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from services import operator_feedback, operator_timeline

router = APIRouter(prefix="/operator", tags=["operator"])


@router.get("/feedback")
def api_operator_feedback(workspace_id: str = "", limit: int = 20) -> dict:
    return operator_feedback.feedback(workspace_id=workspace_id or None, limit=limit)


@router.get("/feedback/latest")
def api_operator_feedback_latest(workspace_id: str = "", limit: int = 8) -> dict:
    return operator_feedback.latest(workspace_id=workspace_id or None, limit=limit)


@router.get("/runs")
def api_operator_runs(workspace_id: str = "", limit: int = 30) -> dict:
    return operator_timeline.list_runs(workspace_id=workspace_id or None, limit=limit)


@router.get("/runs/{run_id}")
def api_operator_run(run_id: str) -> dict:
    result = operator_timeline.get_run(run_id)
    if not result.get("ok"):
        raise HTTPException(404, "Run nicht gefunden.")
    return result


@router.post("/runs/{run_id}/event")
async def api_operator_run_event(run_id: str, req: Request) -> dict:
    body = await req.json()
    try:
        return operator_timeline.add_event(run_id, body if isinstance(body, dict) else {})
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
