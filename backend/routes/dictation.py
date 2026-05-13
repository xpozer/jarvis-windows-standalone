from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from services import dictation

router = APIRouter(prefix="/dictation", tags=["dictation"])


async def read_body(req: Request) -> dict:
    try:
        body = await req.json()
    except Exception:
        return {}
    return body if isinstance(body, dict) else {}


@router.get("/status")
def api_dictation_status():
    return dictation.status()


@router.post("/start")
async def api_dictation_start(req: Request):
    body = await read_body(req)
    return dictation.start_session(source=str(body.get("source") or "manual"))


@router.post("/stop")
async def api_dictation_stop(req: Request):
    body = await read_body(req)
    return dictation.stop_session(transcript=str(body.get("transcript") or ""))


@router.get("/drafts")
def api_dictation_drafts(limit: int = 20):
    return {"ok": True, "drafts": dictation.list_drafts(limit)}


@router.post("/drafts")
async def api_dictation_create_draft(req: Request):
    body = await read_body(req)
    text = str(body.get("text") or body.get("transcript") or "").strip()
    result = dictation.create_draft(
        text=text,
        source=str(body.get("source") or "manual"),
        target=str(body.get("target") or "clipboard"),
    )
    if not result.get("ok"):
        raise HTTPException(status_code=400, detail=result.get("error") or "draft failed")
    return result


@router.post("/drafts/{draft_id}/inserted")
async def api_dictation_mark_inserted(draft_id: str, req: Request):
    body = await read_body(req)
    result = dictation.mark_inserted(draft_id, method=str(body.get("method") or "clipboard_review"))
    if not result.get("ok"):
        raise HTTPException(status_code=404, detail=result.get("error") or "draft not found")
    return result


@router.delete("/drafts")
def api_dictation_clear_drafts():
    return dictation.clear_drafts()
