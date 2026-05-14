"""B10.5 — Permission profile and history API."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from services.permission_profiles import get_profile, get_permission_history, set_profile

router = APIRouter(prefix="/api/permissions", tags=["permissions"])


class ProfileRequest(BaseModel):
    name: str


@router.get("/profile")
def read_profile():
    return get_profile()


@router.post("/profile")
def update_profile(req: ProfileRequest):
    try:
        return set_profile(req.name)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/history")
def read_history(limit: int = 50):
    return {"history": get_permission_history(limit=limit)}
