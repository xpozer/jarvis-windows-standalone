"""B10.8 — First-run wizard API."""

from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel
from services.first_run import advance_step, get_onboarding_status, get_wizard_state, reset_wizard

router = APIRouter(prefix="/api/wizard", tags=["wizard"])


class StepRequest(BaseModel):
    step_id: str


@router.get("/status")
def wizard_status():
    return get_wizard_state()


@router.get("/onboarding")
def onboarding_status():
    return get_onboarding_status()


@router.post("/advance")
def wizard_advance(req: StepRequest):
    return advance_step(req.step_id)


@router.post("/reset")
def wizard_reset():
    return reset_wizard()
