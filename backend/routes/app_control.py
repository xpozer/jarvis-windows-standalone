from __future__ import annotations

from fastapi import APIRouter

from services import app_control, media_control

router = APIRouter(prefix="/app-control", tags=["app-control"])


@router.get("/status")
def status() -> dict:
    return {"ok": True, "status": "active", "capabilities": ["start", "stop", "focus", "media", "now_playing"]}


@router.get("/now-playing")
def now_playing() -> dict:
    return {"ok": True, **media_control.now_playing()}
