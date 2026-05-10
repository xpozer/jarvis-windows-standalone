from __future__ import annotations

from fastapi import APIRouter

from services import operator_feedback

router = APIRouter(prefix="/operator", tags=["operator"])


@router.get("/feedback")
def api_operator_feedback(workspace_id: str = "", limit: int = 20) -> dict:
    return operator_feedback.feedback(workspace_id=workspace_id or None, limit=limit)


@router.get("/feedback/latest")
def api_operator_feedback_latest(workspace_id: str = "", limit: int = 8) -> dict:
    return operator_feedback.latest(workspace_id=workspace_id or None, limit=limit)
