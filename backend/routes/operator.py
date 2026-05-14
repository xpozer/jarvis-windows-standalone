from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from services import operator_feedback, operator_recovery, operator_templates, operator_timeline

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


@router.get("/templates")
def api_operator_templates(workspace_id: str = "", include_disabled: bool = True, limit: int = 50) -> dict:
    return operator_templates.list_templates(workspace_id=workspace_id or None, include_disabled=include_disabled, limit=limit)


@router.post("/templates")
async def api_operator_template_create(req: Request) -> dict:
    body = await req.json()
    try:
        return operator_templates.create_template(body if isinstance(body, dict) else {})
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@router.patch("/templates/{template_id}")
async def api_operator_template_patch(template_id: str, req: Request) -> dict:
    body = await req.json()
    try:
        return operator_templates.patch_template(template_id, body if isinstance(body, dict) else {})
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@router.post("/templates/{template_id}/run")
def api_operator_template_run(template_id: str) -> dict:
    try:
        return operator_templates.run_template(template_id)
    except KeyError as exc:
        raise HTTPException(404, str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(409, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@router.get("/runs/{run_id}")
def api_operator_run(run_id: str) -> dict:
    result = operator_timeline.get_run(run_id)
    if not result.get("ok"):
        raise HTTPException(404, "Run nicht gefunden.")
    return result


@router.get("/runs/{run_id}/report")
def api_operator_run_report(run_id: str) -> dict:
    try:
        return operator_recovery.report(run_id)
    except ValueError as exc:
        raise HTTPException(404, str(exc)) from exc


@router.post("/runs/{run_id}/retry")
async def api_operator_run_retry(run_id: str, req: Request) -> dict:
    body = await req.json()
    try:
        return operator_recovery.retry(run_id, _reason(body))
    except ValueError as exc:
        raise HTTPException(404, str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(409, str(exc)) from exc


@router.post("/runs/{run_id}/resume")
async def api_operator_run_resume(run_id: str, req: Request) -> dict:
    body = await req.json()
    try:
        return operator_recovery.resume(run_id, _reason(body))
    except ValueError as exc:
        raise HTTPException(404, str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(409, str(exc)) from exc


@router.post("/runs/{run_id}/abort")
async def api_operator_run_abort(run_id: str, req: Request) -> dict:
    body = await req.json()
    try:
        return operator_recovery.abort(run_id, _reason(body))
    except ValueError as exc:
        raise HTTPException(404, str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(409, str(exc)) from exc


@router.post("/runs/{run_id}/event")
async def api_operator_run_event(run_id: str, req: Request) -> dict:
    body = await req.json()
    try:
        return operator_timeline.add_event(run_id, body if isinstance(body, dict) else {})
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


def _reason(body: object) -> str:
    return str(body.get("reason") or body.get("detail") or "") if isinstance(body, dict) else ""
