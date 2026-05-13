from __future__ import annotations

from fastapi import APIRouter, Request

from services import first_run

router = APIRouter(prefix="/first-run", tags=["first-run"])


@router.get("/status")
def api_first_run_status():
    return first_run.setup_status()


@router.get("/readiness")
def api_first_run_readiness(provider: str = "", workspace_path: str = ""):
    return first_run.readiness(provider or None, workspace_path or None)


@router.post("/complete")
async def api_first_run_complete(req: Request):
    body = await req.json()
    return first_run.complete_setup(body)


@router.post("/reset")
def api_first_run_reset():
    return first_run.reset_setup()
