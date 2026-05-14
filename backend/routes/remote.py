from __future__ import annotations

from fastapi import APIRouter, Header, HTTPException, Request

from services import remote_access

router = APIRouter(prefix="/remote", tags=["remote"])


@router.get("/status")
def remote_status() -> dict:
    return remote_access.status()


@router.post("/enable")
async def remote_enable(req: Request) -> dict:
    try:
        body = await req.json()
    except Exception:
        body = {}
    label = str(body.get("label") or "Remote Client")
    try:
        ttl = int(body.get("ttl_minutes") or 60)
    except (TypeError, ValueError):
        ttl = 60
    return remote_access.enable(label=label, ttl_minutes=ttl)


@router.post("/disable")
def remote_disable() -> dict:
    return remote_access.disable()


@router.get("/ping")
def remote_ping(
    authorization: str | None = Header(default=None),
    x_jarvis_remote_token: str | None = Header(default=None),
) -> dict:
    token = _extract_token(authorization, x_jarvis_remote_token)
    if token is None:
        raise HTTPException(status_code=401, detail="Remote Token fehlt")
    if not remote_access.authorize(token):
        raise HTTPException(status_code=403, detail="Remote Token ungueltig oder abgelaufen")
    return {"ok": True, "remote": "authorized", "scope": "status-only"}


def _extract_token(authorization: str | None, header_token: str | None) -> str | None:
    if header_token:
        return header_token.strip()
    if authorization:
        prefix = "bearer "
        value = authorization.strip()
        if value.casefold().startswith(prefix):
            return value[len(prefix) :].strip()
    return None
