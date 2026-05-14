from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from services.daily_review import generate_review, get_history, get_today

router = APIRouter(prefix="/api/review", tags=["daily-review"])


class ReviewRequest(BaseModel):
    notes: str = ""


@router.get("/today")
def today():
    review = get_today()
    if not review:
        return {"review": None, "hint": "Noch kein Review für heute. POST /api/review/close-day"}
    return {"review": review}


@router.post("/close-day")
def close_day(body: ReviewRequest):
    return {"review": generate_review(body.notes)}


@router.get("/history")
def history(limit: int = 14):
    return {"reviews": get_history(limit)}
