from __future__ import annotations

from fastapi import APIRouter, Request

from services import plan_engine

router = APIRouter(prefix="/plans", tags=["plans"])


@router.post("/run")
async def plans_run(req: Request) -> dict:
    body = await req.json()
    return plan_engine.run_plan(body if isinstance(body, dict) else {})
