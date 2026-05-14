from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Header
from pydantic import BaseModel
from typing import Optional

from services.mobile_auth import generate_token, validate_token, revoke_token, list_tokens

router = APIRouter(prefix="/api/mobile", tags=["mobile"])


def _require_token(authorization: Optional[str] = Header(None)) -> dict:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Missing or invalid Authorization header")
    raw = authorization.removeprefix("Bearer ").strip()
    entry = validate_token(raw)
    if not entry:
        raise HTTPException(401, "Invalid or expired token")
    return entry


class TokenCreate(BaseModel):
    label: str = "mobile"


@router.post("/tokens")
def create_token(body: TokenCreate):
    """Generate a new mobile bearer token. Show the raw token once — it is not stored."""
    return generate_token(body.label)


@router.get("/tokens")
def get_tokens():
    return {"tokens": list_tokens()}


@router.delete("/tokens/{token_id}")
def delete_token(token_id: str):
    if not revoke_token(token_id):
        raise HTTPException(404, "Token not found")
    return {"ok": True}


@router.get("/status")
def mobile_status(_token: dict = Depends(_require_token)):
    """Authenticated status ping from mobile client."""
    return {"status": "online", "version": "6.6.0"}


@router.get("/briefing")
def mobile_briefing(_token: dict = Depends(_require_token)):
    """Return today's briefing for mobile."""
    try:
        from services.proactive_agent import get_notifications
        notifications = get_notifications(5)
    except Exception:
        notifications = []
    return {
        "briefing": {
            "notifications": notifications,
            "hint": "Verwende POST /api/mobile/chat für Nachrichten.",
        }
    }


class MobileChat(BaseModel):
    message: str
    agent: str = "general"


@router.post("/chat")
async def mobile_chat(body: MobileChat, _token: dict = Depends(_require_token)):
    """Minimal chat bridge for mobile — routes to the general agent."""
    try:
        from services import _runtime as core
        result = await core.run_agent(body.agent, body.message)
        return {"response": result}
    except Exception as e:
        raise HTTPException(500, f"Agent error: {e}")
