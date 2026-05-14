from __future__ import annotations

import uuid
from datetime import datetime
from typing import Any

from config import DATA_DIR
from utils import log, read_json, write_json

CONTACTS_FILE = DATA_DIR / "contacts.json"


def _load() -> list[dict]:
    return read_json(CONTACTS_FILE, [])


def _save(contacts: list[dict]) -> None:
    write_json(CONTACTS_FILE, contacts)


def list_contacts(search: str = "") -> list[dict]:
    contacts = _load()
    if not search:
        return contacts
    q = search.lower()
    return [
        c for c in contacts
        if q in c.get("name", "").lower()
        or q in c.get("email", "").lower()
        or q in c.get("role", "").lower()
        or q in c.get("notes", "").lower()
    ]


def get_contact(contact_id: str) -> dict | None:
    return next((c for c in _load() if c["id"] == contact_id), None)


def add_contact(data: dict) -> dict:
    contacts = _load()
    contact = {
        "id": str(uuid.uuid4())[:8],
        "name": data.get("name", ""),
        "email": data.get("email", ""),
        "phone": data.get("phone", ""),
        "role": data.get("role", ""),
        "company": data.get("company", ""),
        "notes": data.get("notes", ""),
        "follow_up_date": data.get("follow_up_date"),
        "follow_up_reason": data.get("follow_up_reason", ""),
        "tags": data.get("tags", []),
        "interactions": [],
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
    }
    contacts.append(contact)
    _save(contacts)
    log("INFO", "contacts.add", id=contact["id"], name=contact["name"])
    return contact


def update_contact(contact_id: str, data: dict) -> dict | None:
    contacts = _load()
    for c in contacts:
        if c["id"] == contact_id:
            for key in ("name", "email", "phone", "role", "company", "notes", "follow_up_date", "follow_up_reason", "tags"):
                if key in data:
                    c[key] = data[key]
            c["updated_at"] = datetime.utcnow().isoformat()
            _save(contacts)
            return c
    return None


def delete_contact(contact_id: str) -> bool:
    contacts = _load()
    filtered = [c for c in contacts if c["id"] != contact_id]
    if len(filtered) == len(contacts):
        return False
    _save(filtered)
    return True


def log_interaction(contact_id: str, note: str, channel: str = "manual") -> dict | None:
    contacts = _load()
    for c in contacts:
        if c["id"] == contact_id:
            interaction = {
                "id": str(uuid.uuid4())[:8],
                "note": note,
                "channel": channel,
                "at": datetime.utcnow().isoformat(),
            }
            c.setdefault("interactions", []).insert(0, interaction)
            c["interactions"] = c["interactions"][:50]  # keep last 50
            c["updated_at"] = datetime.utcnow().isoformat()
            _save(contacts)
            return interaction
    return None


def get_follow_ups() -> list[dict]:
    """Return contacts with a follow-up date that is today or past."""
    today = datetime.utcnow().date().isoformat()
    result = []
    for c in _load():
        fu = c.get("follow_up_date")
        if fu and fu <= today:
            result.append({
                "id": c["id"],
                "name": c["name"],
                "email": c.get("email"),
                "follow_up_date": fu,
                "follow_up_reason": c.get("follow_up_reason", ""),
            })
    return sorted(result, key=lambda x: x["follow_up_date"])


def who_is(name: str) -> dict | None:
    """Fuzzy search for a person by name fragment."""
    q = name.lower()
    contacts = _load()
    # exact match first
    for c in contacts:
        if c["name"].lower() == q:
            return c
    # partial match
    for c in contacts:
        if q in c["name"].lower():
            return c
    return None
