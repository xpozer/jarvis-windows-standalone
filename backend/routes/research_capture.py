from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from services import research_capture

router = APIRouter(prefix="/research", tags=["research-capture"])


async def read_body(req: Request) -> dict:
    try:
        body = await req.json()
    except Exception:
        return {}
    return body if isinstance(body, dict) else {}


@router.get("/status")
def api_research_status():
    history = research_capture.list_research(limit=1)
    return {
        "ok": True,
        "history_count": history.get("count", 0),
        "max_results": research_capture.MAX_RESULTS,
        "history_file": str(research_capture.RESEARCH_HISTORY_FILE),
    }


@router.post("/ask")
async def api_research_ask(req: Request):
    body = await read_body(req)
    result = research_capture.run_research(
        query=str(body.get("query") or body.get("question") or ""),
        limit=int(body.get("limit") or 6),
    )
    if not result.get("ok"):
        raise HTTPException(status_code=400, detail=result.get("error") or "research failed")
    return result


@router.get("/history")
def api_research_history(limit: int = 20):
    return research_capture.list_research(limit=limit)


@router.get("/history/{research_id}")
def api_research_item(research_id: str):
    result = research_capture.get_research(research_id)
    if not result.get("ok"):
        raise HTTPException(status_code=404, detail=result.get("error") or "not found")
    return result


@router.delete("/history")
def api_research_clear_history():
    return research_capture.clear_history()
