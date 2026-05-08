from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from services.runtime import conversations

router = APIRouter(prefix="/memory", tags=["memory"])


@router.get("/sessions")
def memory_sessions() -> dict:
    return {"ok": True, "sessions": conversations.list_sessions()}


@router.get("/search")
def memory_search(q: str = Query(""), limit: int = Query(6, ge=1, le=20)) -> dict:
    query = q.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Suchbegriff fehlt")
    results = conversations.search_messages(query, limit=limit)
    return {
        "ok": True,
        "query": query,
        "mode": "keyword",
        "results": results,
        "total": len(results),
    }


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
