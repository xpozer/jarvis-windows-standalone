from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

import services.computer_use as cu

router = APIRouter(prefix="/api/computer", tags=["computer-use"])


@router.get("/status")
def status():
    return {
        "available": cu.available(),
        "hint": "Install pyautogui + pillow to enable computer use." if not cu.available() else None,
        "risk": "medium",
    }


@router.get("/screenshot")
def take_screenshot():
    """Capture the current screen. Risk: low (read-only)."""
    try:
        return cu.screenshot()
    except RuntimeError as e:
        raise HTTPException(503, str(e))


class ClickRequest(BaseModel):
    x: int
    y: int
    button: str = "left"


@router.post("/click")
def do_click(body: ClickRequest):
    """Click at screen coordinates. Risk: medium."""
    try:
        return cu.click(body.x, body.y, body.button)
    except RuntimeError as e:
        raise HTTPException(503, str(e))


class TypeRequest(BaseModel):
    text: str


@router.post("/type")
def do_type(body: TypeRequest):
    """Type text at current focus. Risk: medium."""
    if len(body.text) > 1000:
        raise HTTPException(400, "Text too long (max 1000 chars)")
    try:
        return cu.type_text(body.text)
    except RuntimeError as e:
        raise HTTPException(503, str(e))


class ScrollRequest(BaseModel):
    x: int
    y: int
    clicks: int  # positive = up, negative = down


@router.post("/scroll")
def do_scroll(body: ScrollRequest):
    """Scroll at screen coordinates. Risk: medium."""
    try:
        return cu.scroll(body.x, body.y, body.clicks)
    except RuntimeError as e:
        raise HTTPException(503, str(e))


class HotkeyRequest(BaseModel):
    keys: list[str]  # e.g. ["ctrl", "c"]


@router.post("/hotkey")
def do_hotkey(body: HotkeyRequest):
    """Send a keyboard hotkey combination. Risk: high."""
    if not body.keys:
        raise HTTPException(400, "keys must not be empty")
    try:
        return cu.hotkey(*body.keys)
    except RuntimeError as e:
        raise HTTPException(503, str(e))


class MoveRequest(BaseModel):
    x: int
    y: int


@router.post("/move")
def do_move(body: MoveRequest):
    """Move mouse to coordinates. Risk: low."""
    try:
        return cu.move(body.x, body.y)
    except RuntimeError as e:
        raise HTTPException(503, str(e))


@router.get("/pending")
def get_pending():
    """List actions staged and waiting for confirmation."""
    return {"ok": True, "pending": cu.list_pending()}


@router.post("/confirm/{action_id}")
def confirm(action_id: str):
    """Confirm and execute a staged action."""
    result = cu.confirm_action(action_id)
    if not result.get("ok"):
        raise HTTPException(409, result.get("error", "Confirmation failed"))
    return result


@router.delete("/confirm/{action_id}")
def cancel(action_id: str):
    """Cancel a staged action without executing it."""
    result = cu.cancel_action(action_id)
    if not result.get("ok"):
        raise HTTPException(404, result.get("error", "Not found"))
    return result
