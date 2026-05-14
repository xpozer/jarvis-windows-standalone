"""B10.5 — Emergency stop: kills all active agent tasks."""
from __future__ import annotations

from fastapi import APIRouter

from config import AGENT_STATUS_FILE
from utils import log, write_json

router = APIRouter(prefix="/api/agents", tags=["agents"])


@router.post("/emergency-stop")
def emergency_stop():
    write_json(AGENT_STATUS_FILE, {
        "active": None,
        "phase": "emergency_stop",
        "last_agent": None,
        "updated_at": __import__("datetime").datetime.now().isoformat(timespec="seconds"),
        "note": "Emergency Stop ausgelöst",
    })
    log("WARN", "Emergency Stop ausgelöst")
    return {"status": "stopped", "message": "Alle aktiven Agenten wurden gestoppt."}
