from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from services import open_loops

router = APIRouter(prefix="/open-loops", tags=["open-loops"])


@router.get("")
def list_open_loops(workspace_id: str = "", include_closed: bool = False) -> dict:
    return open_loops.list_open_loops(workspace_id or None, include_closed=include_closed)


@router.get("/radar")
def open_loop_radar(workspace_id: str = "") -> dict:
    return open_loops.radar(workspace_id or None)


@router.post("")
async def create_open_loop(req: Request) -> dict:
    body = await req.json()
    try:
        return open_loops.create_open_loop(body)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@router.patch("/{loop_id}")
async def update_open_loop(loop_id: str, req: Request) -> dict:
    body = await req.json()
    try:
        item = open_loops.update_open_loop(loop_id, body)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    if not item:
        raise HTTPException(404, "Open Loop nicht gefunden")
    return item
