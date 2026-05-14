from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from services import vault

router = APIRouter(prefix="/vault", tags=["vault"])


@router.get("/status")
def vault_status() -> dict:
    return vault.status()


@router.post("/credentials")
async def store_credential(req: Request) -> dict:
    body = await req.json()
    try:
        return vault.store_credential(body)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@router.get("/permissions")
def vault_permissions(workspace_id: str = "") -> dict:
    return vault.permissions(workspace_id or None)


@router.patch("/permissions")
async def set_permission(req: Request) -> dict:
    body = await req.json()
    try:
        return vault.set_permission(body)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
