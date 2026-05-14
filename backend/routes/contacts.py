from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional

import services.contacts as svc

router = APIRouter(prefix="/contacts", tags=["contacts"])


class ContactCreate(BaseModel):
    name: str
    email: str = ""
    phone: str = ""
    role: str = ""
    company: str = ""
    notes: str = ""
    follow_up_date: Optional[str] = None
    follow_up_reason: str = ""
    tags: list[str] = []


class ContactUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    role: Optional[str] = None
    company: Optional[str] = None
    notes: Optional[str] = None
    follow_up_date: Optional[str] = None
    follow_up_reason: Optional[str] = None
    tags: Optional[list[str]] = None


class InteractionLog(BaseModel):
    note: str
    channel: str = "manual"


@router.get("/")
def list_all(search: str = ""):
    return {"contacts": svc.list_contacts(search)}


@router.post("/")
def create(body: ContactCreate):
    return svc.add_contact(body.model_dump())


@router.get("/follow-ups")
def follow_ups():
    return {"follow_ups": svc.get_follow_ups()}


@router.get("/who-is/{name}")
def who_is(name: str):
    contact = svc.who_is(name)
    if not contact:
        raise HTTPException(404, f"Contact '{name}' not found")
    return contact


@router.get("/{contact_id}")
def get(contact_id: str):
    contact = svc.get_contact(contact_id)
    if not contact:
        raise HTTPException(404, "Contact not found")
    return contact


@router.patch("/{contact_id}")
def update(contact_id: str, body: ContactUpdate):
    contact = svc.update_contact(contact_id, body.model_dump(exclude_none=True))
    if not contact:
        raise HTTPException(404, "Contact not found")
    return contact


@router.delete("/{contact_id}")
def delete(contact_id: str):
    if not svc.delete_contact(contact_id):
        raise HTTPException(404, "Contact not found")
    return {"ok": True}


@router.post("/{contact_id}/interactions")
def add_interaction(contact_id: str, body: InteractionLog):
    interaction = svc.log_interaction(contact_id, body.note, body.channel)
    if not interaction:
        raise HTTPException(404, "Contact not found")
    return interaction
