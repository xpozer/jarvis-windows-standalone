from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, Request

from services.runtime import audit as runtime_audit
from services.runtime import conversations, memory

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


@router.get("/facts")
def memory_facts(
    limit: int = Query(25, ge=1, le=80),
    workspace_id: str = Query(""),
) -> dict:
    ws = workspace_id.strip() or None
    facts = memory.list_facts(limit=limit, workspace_id=ws)
    return {"ok": True, "facts": facts, "total": len(facts), "workspace_id": ws}


@router.get("/explain")
def memory_explain(
    q: str = Query(""),
    limit: int = Query(8, ge=1, le=20),
    workspace_id: str = Query(""),
) -> dict:
    query = q.strip()
    if not query:
        raise HTTPException(status_code=400, detail="Suchbegriff fehlt")
    ws = workspace_id.strip() or None
    fact_items = memory.explain_facts(query, limit=limit, workspace_id=ws)
    message_items = [
        {
            "kind": "memory_message",
            "id": item["message_id"],
            "message_id": item["message_id"],
            "session_id": item["session_id"],
            "session_title": item.get("session_title"),
            "role": item.get("role"),
            "text": item.get("snippet"),
            "snippet": item.get("snippet"),
            "created_at": item.get("time"),
            "source_type": "conversation",
            "source_ref": f"conversations:{item['session_id']}/{item['message_id']}",
            "confidence": None,
            "reason": f"Frueheres Gespraech passt zur Anfrage '{query}'.",
        }
        for item in conversations.search_messages(query, limit=limit, workspace_id=ws)
    ]
    items = (fact_items + message_items)[:limit]
    return {
        "ok": True,
        "query": query,
        "workspace_id": ws,
        "items": items,
        "count": len(items),
        "answer": _explain_answer(query, items),
    }


@router.post("/forget/preview")
async def memory_forget_preview(req: Request) -> dict:
    body = await read_json(req)
    query = str(body.get("query") or "").strip()
    if not query:
        raise HTTPException(status_code=400, detail="Suchbegriff fehlt")
    workspace_id = str(body.get("workspace_id") or "").strip() or None
    limit = max(1, min(50, int(body.get("limit") or 20)))
    items = _forget_candidates(query, workspace_id, limit)
    return {
        "ok": True,
        "query": query,
        "workspace_id": workspace_id,
        "items": items,
        "count": len(items),
        "requires_confirmation": True,
    }


@router.post("/forget/confirm")
async def memory_forget_confirm(req: Request) -> dict:
    body = await read_json(req)
    query = str(body.get("query") or "").strip()
    if not query:
        raise HTTPException(status_code=400, detail="Suchbegriff fehlt")
    workspace_id = str(body.get("workspace_id") or "").strip() or None
    requested_ids = body.get("item_ids")
    if not isinstance(requested_ids, list) or not requested_ids:
        raise HTTPException(status_code=400, detail="item_ids fehlen")
    allowed = {item["id"]: item for item in _forget_candidates(query, workspace_id, 80)}
    deleted = {"facts": 0, "messages": 0}
    for item_id in [str(item) for item in requested_ids]:
        item = allowed.get(item_id)
        if not item:
            continue
        if item["kind"] == "memory_fact" and memory.delete_fact(item_id).get("ok"):
            deleted["facts"] += 1
        if item["kind"] == "memory_message" and conversations.delete_message(item_id):
            deleted["messages"] += 1
    runtime_audit.audit(
        "memory",
        "memory.forget.confirmed",
        f"Vergessen bestaetigt: {query}",
        "medium",
        {"workspace_id": workspace_id, "query": query, "deleted": deleted},
    )
    return {"ok": True, "query": query, "workspace_id": workspace_id, "deleted": deleted}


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


def _explain_answer(query: str, items: list[dict]) -> str:
    if not items:
        return f"Ich habe keine gespeicherte Quelle zu '{query}' gefunden."
    fact_count = sum(1 for item in items if item.get("kind") == "memory_fact")
    message_count = sum(1 for item in items if item.get("kind") == "memory_message")
    parts = []
    if fact_count:
        parts.append(f"{fact_count} gespeicherte Fakten")
    if message_count:
        parts.append(f"{message_count} fruehere Gespraechstreffer")
    return f"Ich weiss das aus {', '.join(parts)}. Jede Quelle ist in den Treffern aufgefuehrt."


def _forget_candidates(query: str, workspace_id: str | None, limit: int) -> list[dict]:
    fact_items = [
        {
            "kind": "memory_fact",
            "id": item["id"],
            "text": item["fact_text"],
            "workspace_id": item.get("workspace_id") or "default",
            "source_type": item.get("source_type"),
            "source_ref": item.get("source_ref"),
            "created_at": item.get("created_at"),
            "reason": f"Fakt enthaelt Treffer zu '{query}'.",
        }
        for item in memory.search_facts(query, limit=limit, workspace_id=workspace_id)
    ]
    message_items = [
        {
            "kind": "memory_message",
            "id": item["message_id"],
            "message_id": item["message_id"],
            "session_id": item["session_id"],
            "session_title": item.get("session_title"),
            "role": item.get("role"),
            "text": item.get("snippet"),
            "created_at": item.get("time"),
            "source_type": "conversation",
            "source_ref": f"conversations:{item['session_id']}/{item['message_id']}",
            "reason": f"Gespraech enthaelt Treffer zu '{query}'.",
        }
        for item in conversations.search_messages(query, limit=limit, workspace_id=workspace_id)
    ]
    return (fact_items + message_items)[:limit]
