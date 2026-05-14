from __future__ import annotations

from fastapi import APIRouter

from services.smart_briefing import assemble_briefing, get_history

router = APIRouter(prefix="/api/briefing", tags=["briefing"])


@router.get("/today")
def today():
    return assemble_briefing()


@router.get("/history")
def history(limit: int = 7):
    return {"briefings": get_history(limit)}
