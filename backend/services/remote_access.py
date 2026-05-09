from __future__ import annotations

import hashlib
import json
import secrets
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from config import DATA_DIR
from services.runtime.audit import audit

REMOTE_STATE_FILE = DATA_DIR / "remote_access.json"


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.isoformat(timespec="seconds")


def _load() -> dict[str, Any]:
    if not REMOTE_STATE_FILE.exists():
        return _default_state()
    try:
        data = json.loads(REMOTE_STATE_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else _default_state()
    except Exception:
        return _default_state()


def _save(data: dict[str, Any]) -> None:
    Path(REMOTE_STATE_FILE).parent.mkdir(parents=True, exist_ok=True)
    REMOTE_STATE_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def _audit(event: str, message: str, risk: str, meta: dict[str, Any]) -> None:
    try:
        audit("remote", event, message, risk, meta)
    except Exception:
        pass


def _default_state() -> dict[str, Any]:
    return {
        "enabled": False,
        "label": "",
        "token_hash": "",
        "created_at": "",
        "expires_at": "",
        "last_seen_at": "",
    }


def _hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _expired(state: dict[str, Any]) -> bool:
    expires = str(state.get("expires_at") or "")
    if not expires:
        return False
    try:
        return datetime.fromisoformat(expires) <= _now()
    except Exception:
        return True


def status() -> dict[str, Any]:
    state = _load()
    enabled = bool(state.get("enabled")) and bool(state.get("token_hash")) and not _expired(state)
    if bool(state.get("enabled")) and not enabled:
        state["enabled"] = False
        _save(state)
    return {
        "ok": True,
        "enabled": enabled,
        "label": state.get("label") or "",
        "token_configured": bool(state.get("token_hash")) and enabled,
        "created_at": state.get("created_at") or "",
        "expires_at": state.get("expires_at") or "",
        "last_seen_at": state.get("last_seen_at") or "",
        "auth_header": "Authorization: Bearer <token> oder X-JARVIS-REMOTE-TOKEN",
        "scope": "status-only",
    }


def enable(label: str = "", ttl_minutes: int = 60) -> dict[str, Any]:
    ttl = max(5, min(int(ttl_minutes or 60), 24 * 60))
    token = secrets.token_urlsafe(32)
    now = _now()
    state = {
        "enabled": True,
        "label": (label or "Remote Client").strip()[:80],
        "token_hash": _hash_token(token),
        "created_at": _iso(now),
        "expires_at": _iso(now + timedelta(minutes=ttl)),
        "last_seen_at": "",
    }
    _save(state)
    _audit("remote.enabled", "Remote/LAN Zugriff aktiviert", "medium", {"label": state["label"], "ttl_minutes": ttl})
    return {**status(), "token": token}


def disable() -> dict[str, Any]:
    state = _load()
    label = state.get("label") or ""
    _save(_default_state())
    _audit("remote.disabled", "Remote/LAN Zugriff deaktiviert", "medium", {"label": label})
    return status()


def authorize(token: str | None) -> bool:
    state = _load()
    if not token or not bool(state.get("enabled")) or _expired(state):
        return False
    expected = str(state.get("token_hash") or "")
    if not expected or not secrets.compare_digest(_hash_token(token), expected):
        return False
    state["last_seen_at"] = _iso(_now())
    _save(state)
    _audit("remote.authorized_ping", "Remote/LAN Token erfolgreich geprueft", "low", {"label": state.get("label") or ""})
    return True
