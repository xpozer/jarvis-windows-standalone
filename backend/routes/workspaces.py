"""Workspace routes — W1 Workspace Layer.

Sechs Default-Workspaces werden beim DB-Init geseedet. CREATE/UPDATE/DELETE
sind im MVP nicht freigegeben (kommt mit Skill-/Settings-UI spaeter).
"""

from __future__ import annotations

from fastapi import APIRouter, HTTPException
from services.runtime import conversations

router = APIRouter(prefix="/workspaces", tags=["workspaces"])


@router.get("")
def list_workspaces() -> dict:
    """List all workspaces."""
    return {"ok": True, "workspaces": conversations.list_workspaces()}


@router.get("/{workspace_id}")
def get_workspace(workspace_id: str) -> dict:
    items = conversations.list_workspaces()
    match = next((w for w in items if w["id"] == workspace_id), None)
    if not match:
        raise HTTPException(status_code=404, detail="Workspace nicht gefunden")
    return {"ok": True, "workspace": match}


from pydantic import BaseModel
from services import workspace_permissions


class WorkspacePermissionsUpdate(BaseModel):
    mode: str


@router.get("/{workspace_id}/permissions")
def get_permissions(workspace_id: str) -> dict:
    mode = workspace_permissions.get_mode(workspace_id)
    return {"ok": True, "workspace_id": workspace_id, "mode": mode}


@router.put("/{workspace_id}/permissions")
def set_permissions(workspace_id: str, body: WorkspacePermissionsUpdate) -> dict:
    try:
        result = workspace_permissions.set_mode(workspace_id, body.mode)
    except ValueError as exc:
        from fastapi import HTTPException
        raise HTTPException(status_code=422, detail=str(exc))
    return {"ok": True, **result}
