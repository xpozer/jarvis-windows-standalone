from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional

import services.capture as svc

router = APIRouter(prefix="/capture", tags=["capture"])


class CaptureInput(BaseModel):
    text: str
    category: Optional[str] = None  # task | note | reminder | calendar | None (auto)


@router.post("/")
def do_capture(body: CaptureInput):
    return svc.capture(body.text, body.category)


@router.get("/recent")
def get_recent(limit: int = 20):
    return {"entries": svc.recent_captures(limit)}
