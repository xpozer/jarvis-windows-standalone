from __future__ import annotations

import hashlib
import secrets
import uuid
from datetime import datetime, timedelta
from typing import Any

from config import DATA_DIR
from utils import log, read_json, write_json

TOKENS_FILE = DATA_DIR / "mobile_tokens.json"
TOKEN_TTL_DAYS = 30


def _load_tokens() -> dict:
    return read_json(TOKENS_FILE, {})


def _save_tokens(tokens: dict) -> None:
    write_json(TOKENS_FILE, tokens)


def generate_token(label: str = "mobile") -> dict:
    raw = secrets.token_urlsafe(32)
    token_id = str(uuid.uuid4())[:8]
    hashed = hashlib.sha256(raw.encode()).hexdigest()
    tokens = _load_tokens()
    tokens[token_id] = {
        "id": token_id,
        "label": label,
        "hash": hashed,
        "created_at": datetime.utcnow().isoformat(),
        "expires_at": (datetime.utcnow() + timedelta(days=TOKEN_TTL_DAYS)).isoformat(),
        "last_used": None,
    }
    _save_tokens(tokens)
    log("INFO", "mobile.token.generated", token_id=token_id, label=label)
    return {"token_id": token_id, "token": raw, "expires_days": TOKEN_TTL_DAYS}


def validate_token(raw: str) -> dict | None:
    hashed = hashlib.sha256(raw.encode()).hexdigest()
    tokens = _load_tokens()
    for token_id, entry in tokens.items():
        if entry["hash"] != hashed:
            continue
        expires = datetime.fromisoformat(entry["expires_at"])
        if datetime.utcnow() > expires:
            return None
        # update last_used
        entry["last_used"] = datetime.utcnow().isoformat()
        _save_tokens(tokens)
        return entry
    return None


def revoke_token(token_id: str) -> bool:
    tokens = _load_tokens()
    if token_id not in tokens:
        return False
    del tokens[token_id]
    _save_tokens(tokens)
    log("INFO", "mobile.token.revoked", token_id=token_id)
    return True


def list_tokens() -> list[dict]:
    tokens = _load_tokens()
    return [
        {k: v for k, v in entry.items() if k != "hash"}
        for entry in tokens.values()
    ]
