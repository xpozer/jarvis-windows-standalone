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
