from __future__ import annotations

from fastapi import APIRouter, Request

from services import proactive_triggers

router = APIRouter(prefix="/proactive", tags=["proactive"])


@router.get("/triggers")
def proactive_registry() -> dict:
    return proactive_triggers.registry()


@router.post("/trigger")
async def proactive_trigger(req: Request) -> dict:
    body = await req.json()
    data = body if isinstance(body, dict) else {}
    trigger_id = str(data.get("trigger_id") or data.get("id") or "").strip()
    payload = data.get("payload") if isinstance(data.get("payload"), dict) else {}
    return proactive_triggers.emit(trigger_id, payload)
