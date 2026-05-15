from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

import services.email_service as svc

router = APIRouter(prefix="/email", tags=["email"])


class SendRequest(BaseModel):
    to: str
    subject: str
    body: str
    reply_to_id: Optional[str] = None


@router.get("/status")
def email_status():
    return svc.status()


@router.get("/inbox")
def get_inbox(limit: int = 10, folder: str = "INBOX"):
    return {"messages": svc.fetch_inbox(limit=limit, folder=folder)}


@router.get("/inbox/{seq}")
def get_message(seq: str):
    msg = svc.fetch_message(seq)
    if not msg:
        raise HTTPException(404, "Message not found")
    return msg


@router.post("/send")
def send(body: SendRequest):
    result = svc.send_email(body.to, body.subject, body.body, body.reply_to_id)
    if not result["ok"]:
        raise HTTPException(500, result.get("error", "Send failed"))
    return result


@router.get("/digest")
def get_digest(limit: int = 5):
    return svc.digest(limit=limit)


class DraftRequest(BaseModel):
    prompt: str
    to: str = ""
    context: str = ""
    reply_to_seq: Optional[str] = None
    language: str = "de"


@router.post("/draft")
def email_draft(body: DraftRequest):
    result = svc.generate_draft(
        prompt=body.prompt,
        to=body.to,
        context=body.context,
        reply_to_seq=body.reply_to_seq,
        language=body.language,
    )
    if not result.get("ok"):
        raise HTTPException(500, result.get("error", "Draft generation failed"))
    return result
