from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request

from services import approval_center

router = APIRouter(prefix="/approvals", tags=["approvals"])


async def read_body(req: Request) -> dict:
    try:
        body = await req.json()
    except Exception:
        return {}
    return body if isinstance(body, dict) else {}


@router.get("/status")
def api_approval_status():
    pending = approval_center.list_approvals(status="pending", limit=1)
    all_items = approval_center.list_approvals(limit=1)
    return {
        "ok": True,
        "pending_count": pending.get("count", 0),
        "total_count": all_items.get("count", 0),
        "risk_levels": sorted(approval_center.ALLOWED_RISK_LEVELS),
        "statuses": sorted(approval_center.ALLOWED_STATUSES),
    }


@router.get("")
def api_approval_list(status: str = "", limit: int = 50):
    return approval_center.list_approvals(status=status or None, limit=limit)


@router.post("")
async def api_approval_request(req: Request):
    body = await read_body(req)
    result = approval_center.request_approval(
        title=str(body.get("title") or ""),
        description=str(body.get("description") or ""),
        risk_level=str(body.get("risk_level") or "medium"),
        action_type=str(body.get("action_type") or "generic"),
        payload=body.get("payload") if isinstance(body.get("payload"), dict) else {},
        source=str(body.get("source") or "manual"),
    )
    if not result.get("ok"):
        raise HTTPException(status_code=400, detail=result.get("error") or "approval request failed")
    return result


@router.get("/{approval_id}")
def api_approval_get(approval_id: str):
    result = approval_center.get_approval(approval_id)
    if not result.get("ok"):
        raise HTTPException(status_code=404, detail=result.get("error") or "approval not found")
    return result


@router.post("/{approval_id}/approve")
async def api_approval_approve(approval_id: str, req: Request):
    body = await read_body(req)
    result = approval_center.approve(approval_id, reason=str(body.get("reason") or ""))
    if not result.get("ok"):
        raise HTTPException(status_code=400, detail=result)
    return result


@router.post("/{approval_id}/deny")
async def api_approval_deny(approval_id: str, req: Request):
    body = await read_body(req)
    result = approval_center.deny(approval_id, reason=str(body.get("reason") or ""))
    if not result.get("ok"):
        raise HTTPException(status_code=400, detail=result)
    return result


@router.delete("/decided")
def api_approval_clear_decided():
    return approval_center.clear_decided()


@router.post("/demo")
def api_approval_seed_demo():
    return approval_center.seed_demo_items()
