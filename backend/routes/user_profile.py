from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request
from services import user_profile as profile_svc

router = APIRouter(prefix="/api/profile", tags=["user-profile"])


@router.get("")
def profile_get() -> dict:
    return {"ok": True, "profile": profile_svc.get_all()}


@router.patch("")
async def profile_update(req: Request) -> dict:
    try:
        body = await req.json()
    except Exception:
        raise HTTPException(400, "JSON body erwartet")
    if not isinstance(body, dict) or not body:
        raise HTTPException(400, "Leerer Body")
    fields = {str(k): str(v) for k, v in body.items() if k and v is not None}
    if not fields:
        raise HTTPException(400, "Keine gueltigen Felder")
    updated = profile_svc.set_many(fields)
    return {"ok": True, "profile": updated}


@router.delete("/{key}")
def profile_delete_key(key: str) -> dict:
    deleted = profile_svc.delete(key)
    if not deleted:
        raise HTTPException(404, f"Schluessel '{key}' nicht gefunden")
    return {"ok": True, "deleted": key}


@router.delete("")
def profile_reset() -> dict:
    profile_svc.reset()
    return {"ok": True, "profile": {}}


@router.get("/context")
def profile_context() -> dict:
    return {"ok": True, "context_string": profile_svc.as_context_string()}
