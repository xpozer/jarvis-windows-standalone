from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

import services.focus_mode as svc

router = APIRouter(prefix="/focus", tags=["focus"])


class StartRequest(BaseModel):
    goal: str = ""
    mode: str = "focus"  # focus | short_break | long_break
    duration_minutes: Optional[int] = None


class EndRequest(BaseModel):
    accomplishment: str = ""


@router.get("/status")
def status():
    return svc.get_status()


@router.post("/start")
def start(body: StartRequest):
    return svc.start_session(body.goal, body.mode, body.duration_minutes)


@router.post("/end")
def end(body: EndRequest):
    return svc.end_session(body.accomplishment)


@router.get("/dnd")
def dnd_status():
    return {"dnd": svc.is_dnd()}


@router.post("/dnd")
def set_dnd(enabled: bool = True):
    return svc.set_dnd(enabled)


@router.get("/log")
def get_log(limit: int = 20):
    return {"sessions": svc.get_log(limit)}


@router.get("/today")
def today():
    return svc.today_summary()
