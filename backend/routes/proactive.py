from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from services.proactive_agent import (
    add_trigger,
    dismiss_notification,
    evaluate_triggers,
    fire_trigger,
    get_notifications,
    get_triggers,
    remove_trigger,
)

router = APIRouter(prefix="/api/proactive", tags=["proactive"])


class TriggerCreate(BaseModel):
    name: str
    type: str  # time | event | threshold
    enabled: bool = True
    config: dict = {}
    action: str = "nudge"
    message: str = ""
    risk: str = "low"


@router.get("/triggers")
def list_triggers():
    return {"triggers": get_triggers()}


@router.post("/triggers")
def create_trigger(body: TriggerCreate):
    return {"trigger": add_trigger(body.model_dump())}


@router.delete("/triggers/{trigger_id}")
def delete_trigger(trigger_id: str):
    if not remove_trigger(trigger_id):
        raise HTTPException(404, "Trigger not found")
    return {"ok": True}


@router.post("/triggers/{trigger_id}/fire")
def fire_trigger_manual(trigger_id: str):
    triggers = get_triggers()
    trigger = next((t for t in triggers if t["id"] == trigger_id), None)
    if not trigger:
        raise HTTPException(404, "Trigger not found")
    return {"notification": fire_trigger(trigger)}


@router.get("/notifications")
def list_notifications(limit: int = 20):
    return {"notifications": get_notifications(limit)}


@router.post("/notifications/{notification_id}/dismiss")
def dismiss(notification_id: str):
    if not dismiss_notification(notification_id):
        raise HTTPException(404, "Notification not found")
    return {"ok": True}


@router.get("/status")
def proactive_status():
    triggers = get_triggers()
    notifications = get_notifications(5)
    return {
        "active_triggers": sum(1 for t in triggers if t.get("enabled", True)),
        "total_triggers": len(triggers),
        "pending_notifications": len(notifications),
        "recent": notifications[:3],
    }


@router.post("/evaluate")
def evaluate():
    fired = evaluate_triggers()
    return {"fired": len(fired), "notifications": fired}
