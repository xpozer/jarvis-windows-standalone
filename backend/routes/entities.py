from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from services import entities

router = APIRouter(prefix="/entities", tags=["entities"])


@router.get("/search")
def search_entities(q: str = "", workspace_id: str = "", limit: int = 20, entity_type: str = "") -> dict:
    items = entities.search_entities(
        q,
        workspace_id=workspace_id or None,
        limit=limit,
        entity_type=entity_type or None,
    )
    return {"ok": True, "count": len(items), "entities": items}


@router.post("")
async def create_entity(req: Request) -> dict:
    body = await req.json()
    try:
        item = entities.upsert_entity(
            entity_type=str(body.get("entity_type") or "thing"),
            name=str(body.get("name") or body.get("canonical_name") or ""),
            aliases=body.get("aliases") if isinstance(body.get("aliases"), list) else [],
            tags=body.get("tags") if isinstance(body.get("tags"), list) else [],
            workspace_id=str(body.get("workspace_id") or "default"),
            source_type=str(body.get("source_type") or "manual"),
            source_ref=str(body.get("source_ref") or "") or None,
            metadata=body.get("metadata") if isinstance(body.get("metadata"), dict) else {},
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    return {"ok": True, "entity": item}


@router.patch("/{entity_id}")
async def patch_entity(entity_id: str, req: Request) -> dict:
    body = await req.json()
    item = entities.update_entity(entity_id, body if isinstance(body, dict) else {})
    if not item:
        raise HTTPException(404, "Entity nicht gefunden.")
    return {"ok": True, "entity": item}


@router.post("/rebuild")
async def rebuild_entities(req: Request) -> dict:
    body = await req.json()
    workspace_id = str(body.get("workspace_id") or "").strip() or None
    return entities.rebuild_entities(workspace_id=workspace_id)


@router.get("/forget-preview")
def forget_preview(q: str, workspace_id: str = "", limit: int = 30) -> dict:
    return entities.forget_preview(q, workspace_id=workspace_id or None, limit=limit)
