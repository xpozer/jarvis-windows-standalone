from __future__ import annotations

from fastapi import APIRouter, HTTPException

from services.runtime import conversations

router = APIRouter(prefix="/memory", tags=["memory"])


@router.get("/sessions")
def memory_sessions() -> dict:
    return {"ok": True, "sessions": conversations.list_sessions()}


@router.get("/session/{session_id}")
def memory_session(session_id: str) -> dict:
    session = conversations.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Memory Session nicht gefunden")
    return {"ok": True, **session}


@router.delete("/session/{session_id}")
def memory_session_delete(session_id: str) -> dict:
    if not conversations.delete_session(session_id):
        raise HTTPException(status_code=404, detail="Memory Session nicht gefunden")
    return {"ok": True, "deleted": session_id}
