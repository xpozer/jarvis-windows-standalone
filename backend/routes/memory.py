from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, Request

from services.runtime import conversations

router = APIRouter(prefix="/memory", tags=["memory"])


async def read_json(req: Request) -> dict:
    try:
        body = await req.json()
    except Exception:
        return {}
    return body if isinstance(body, dict) else {}


@router.get("/sessions")
def memory_sessions(workspace_id: str = Query("", description="Optional workspace filter")) -> dict:
    ws = workspace_id.strip() or None
    return {"ok": True, "sessions": conversations.list_sessions(workspace_id=ws), "workspace_id": ws}


@router.get("/search")
def memory_search(
    q: str = Query(""),
    limit: int = Query(6, ge=1, le=20),
    workspace_id: str = Query(""),
) -> dict:
    query = q.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Suchbegriff fehlt")
    ws = workspace_id.strip() or None
    results = conversations.search_messages(query, limit=limit, workspace_id=ws)
    return {
        "ok": True,
        "query": query,
        "mode": "keyword",
        "results": results,
        "total": len(results),
        "workspace_id": ws,
    }


@router.get("/editor")
def memory_editor(
    limit: int = Query(20, ge=1, le=80),
    workspace_id: str = Query(""),
) -> dict:
    ws = workspace_id.strip() or None
    stats = conversations.memory_stats()
    return {
        "ok": True,
        **stats,
        "sessions": conversations.list_sessions_with_messages(limit=limit, workspace_id=ws),
        "workspace_id": ws,
    }


@router.get("/session/{session_id}")
def memory_session(session_id: str) -> dict:
    session = conversations.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Memory Session nicht gefunden")
    return {"ok": True, **session}


@router.patch("/session/{session_id}")
async def memory_session_rename(session_id: str, req: Request) -> dict:
    body = await read_json(req)
    title = str(body.get("title") or "").strip()
    if not title:
        raise HTTPException(status_code=400, detail="Titel fehlt")
    session = conversations.rename_session(session_id, title)
    if not session:
        raise HTTPException(status_code=404, detail="Memory Session nicht gefunden")
    return {"ok": True, "session": session}


@router.delete("/session/{session_id}")
def memory_session_delete(session_id: str) -> dict:
    if not conversations.delete_session(session_id):
        raise HTTPException(status_code=404, detail="Memory Session nicht gefunden")
    return {"ok": True, "deleted": session_id}


@router.delete("/message/{message_id}")
def memory_message_delete(message_id: str) -> dict:
    deleted = conversations.delete_message(message_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Memory Nachricht nicht gefunden")
    return {"ok": True, "deleted": deleted["message_id"], "session_id": deleted["session_id"]}


@router.get("/workspaces")
def memory_workspaces() -> dict:
    """List all workspaces (default seed + future custom ones)."""
    return {"ok": True, "workspaces": conversations.list_workspaces()}
