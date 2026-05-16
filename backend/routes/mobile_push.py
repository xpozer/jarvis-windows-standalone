"""B12 M7 — Web Push subscription management routes."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from services import web_push

router = APIRouter()


@router.get("/mobile/vapid-public-key")
def vapid_public_key():
    key = web_push.get_public_key()
    if not key:
        raise HTTPException(status_code=503, detail="VAPID keys nicht verfügbar (cryptography-Paket fehlt)")
    return {"public_key": key}


@router.post("/mobile/push-subscribe")
async def push_subscribe(req: Request):
    sub = await req.json()
    ok = web_push.add_subscription(sub)
    return {"ok": ok}


@router.delete("/mobile/push-subscribe")
async def push_unsubscribe(req: Request):
    body = await req.json()
    ok = web_push.remove_subscription(body.get("endpoint", ""))
    return {"ok": ok}
