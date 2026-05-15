from __future__ import annotations

import socket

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


def _local_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


@router.post("/pair")
def create_pairing(body: TokenCreate):
    """Generate a one-time pairing token and return the full pairing URL for QR display."""
    token_data = generate_token(body.label or "mobile-pair")
    local_ip = _local_ip()
    base_url = f"http://{local_ip}:8000"
    pairing_url = f"{base_url}/api/mobile/pair-complete?token={token_data['token']}"
    return {
        "ok": True,
        "pairing_url": pairing_url,
        "base_url": base_url,
        "token_id": token_data["id"],
        "token": token_data["token"],
        "expires_at": token_data["expires_at"],
        "local_ip": local_ip,
        "instructions": "Scan with mobile browser on the same WiFi network.",
    }


@router.get("/pair-complete")
def pair_complete(token: str):
    """Landing page after scanning QR — validates token and confirms pairing."""
    entry = validate_token(token)
    if not entry:
        raise HTTPException(401, "Invalid or expired pairing token")
    return {
        "ok": True,
        "paired": True,
        "label": entry.get("label"),
        "token": token,
        "api_base": "/api/mobile",
        "message": "Mobile erfolgreich verbunden. Nutze den Bearer Token fuer API-Anfragen.",
    }
