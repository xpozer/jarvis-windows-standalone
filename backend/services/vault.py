from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config import DATA_DIR, PROVIDER_CONFIG

CREDENTIAL_VAULT_FILE = DATA_DIR / "credential_vault.json"
TOOL_PERMISSIONS_FILE = DATA_DIR / "tool_permissions.json"

ACCESS_ORDER = {"none": 0, "read": 1, "write": 2, "full": 3}
PROVIDER_IDS = ("ollama", "anthropic", "openai", "groq", "gemini", "openrouter")

TOOL_POLICY: dict[str, dict[str, Any]] = {
    "filesystem.list_dir": {"required_access": "read", "required_credentials": []},
    "filesystem.read_text": {"required_access": "read", "required_credentials": []},
    "filesystem.write_text": {"required_access": "write", "required_credentials": []},
    "diagnostics.run_check": {"required_access": "read", "required_credentials": []},
    "desktop.list_windows": {"required_access": "read", "required_credentials": []},
    "desktop.active_window": {"required_access": "read", "required_credentials": []},
    "desktop.screenshot_meta": {"required_access": "read", "required_credentials": []},
    "desktop.click": {"required_access": "full", "required_credentials": []},
    "desktop.type_text": {"required_access": "full", "required_credentials": []},
    "email.create_draft": {"required_access": "write", "required_credentials": ["email"]},
    "calendar.create_draft": {"required_access": "write", "required_credentials": ["calendar"]},
}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _read_json(path: Path, fallback: Any) -> Any:
    if not path.exists():
        return fallback
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return fallback


def _write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def _mask(secret: str) -> str:
    value = str(secret or "")
    if not value:
        return ""
    if len(value) <= 8:
        return f"{value[:2]}***{value[-1:]}"
    return f"{value[:4]}...{value[-4:]}"


def _hash(secret: str) -> str:
    return hashlib.sha256(secret.encode("utf-8")).hexdigest()


def _credential_rows() -> list[dict[str, Any]]:
    data = _read_json(CREDENTIAL_VAULT_FILE, [])
    return data if isinstance(data, list) else []


def status() -> dict[str, Any]:
    local = {str(item.get("id")): item for item in _credential_rows() if isinstance(item, dict)}
    credentials: list[dict[str, Any]] = []
    for provider_id in PROVIDER_IDS:
        cfg = PROVIDER_CONFIG.get(provider_id, {})
        key = str(cfg.get("api_key") or "")
        if provider_id == "ollama":
            credentials.append({
                "id": provider_id,
                "label": "Ollama lokal",
                "status": "local",
                "source": "local",
                "masked": "",
                "expires_at": "",
            })
            continue
        local_item = local.get(provider_id)
        status_value = "present" if key or local_item else "missing"
        credentials.append({
            "id": provider_id,
            "label": provider_id,
            "status": status_value,
            "source": "env" if key else ("vault" if local_item else "missing"),
            "masked": _mask(key) if key else str(local_item.get("masked") if local_item else ""),
            "expires_at": str(local_item.get("expires_at") if local_item else ""),
        })
    for item in local.values():
        cred_id = str(item.get("id") or "")
        if cred_id in PROVIDER_IDS:
            continue
        credentials.append(_public_credential(item))
    return {"ok": True, "credentials": credentials, "count": len(credentials)}


def store_credential(body: dict[str, Any]) -> dict[str, Any]:
    cred_id = str(body.get("id") or "").strip().lower()
    secret = str(body.get("secret") or body.get("value") or "").strip()
    if not cred_id:
        raise ValueError("Credential ID fehlt.")
    if not secret:
        raise ValueError("Secret fehlt.")
    rows = [item for item in _credential_rows() if str(item.get("id")) != cred_id]
    item = {
        "id": cred_id,
        "label": str(body.get("label") or cred_id)[:120],
        "status": "present",
        "masked": _mask(secret),
        "secret_hash": _hash(secret),
        "length": len(secret),
        "expires_at": str(body.get("expires_at") or ""),
        "updated_at": _now(),
        "vault_id": str(uuid.uuid4()),
    }
    rows.insert(0, item)
    _write_json(CREDENTIAL_VAULT_FILE, rows)
    return _public_credential(item)


def _public_credential(item: dict[str, Any]) -> dict[str, Any]:
    return {
        "id": item.get("id"),
        "label": item.get("label") or item.get("id"),
        "status": item.get("status") or "present",
        "source": "vault",
        "masked": item.get("masked") or "",
        "expires_at": item.get("expires_at") or "",
        "updated_at": item.get("updated_at") or "",
    }


def tool_policy(tool_id: str) -> dict[str, Any]:
    return {
        "tool_id": tool_id,
        "required_access": TOOL_POLICY.get(tool_id, {}).get("required_access", "full"),
        "required_credentials": list(TOOL_POLICY.get(tool_id, {}).get("required_credentials", [])),
    }


def decorate_tool(tool: dict[str, Any]) -> dict[str, Any]:
    tool_id = str(tool.get("id") or tool.get("name") or "")
    policy = tool_policy(tool_id)
    return {**tool, **policy}


def permissions(workspace_id: str | None = None) -> dict[str, Any]:
    data = _read_json(TOOL_PERMISSIONS_FILE, {"workspaces": {}})
    if not isinstance(data, dict):
        data = {"workspaces": {}}
    workspaces = data.setdefault("workspaces", {})
    if workspace_id:
        return {"ok": True, "workspace_id": workspace_id, "tools": workspaces.get(workspace_id, {})}
    return {"ok": True, "workspaces": workspaces}


def set_permission(body: dict[str, Any]) -> dict[str, Any]:
    workspace_id = str(body.get("workspace_id") or "default").strip() or "default"
    tool_id = str(body.get("tool_id") or "").strip()
    access = str(body.get("access") or "none").strip().lower()
    if not tool_id:
        raise ValueError("tool_id fehlt.")
    if access not in ACCESS_ORDER:
        raise ValueError("Ungueltiges Access-Level.")
    data = _read_json(TOOL_PERMISSIONS_FILE, {"workspaces": {}})
    if not isinstance(data, dict):
        data = {"workspaces": {}}
    workspaces = data.setdefault("workspaces", {})
    workspace_tools = workspaces.setdefault(workspace_id, {})
    workspace_tools[tool_id] = {"access": access, "updated_at": _now()}
    _write_json(TOOL_PERMISSIONS_FILE, data)
    return {"ok": True, "workspace_id": workspace_id, "tool_id": tool_id, "access": access}


def ensure_tool_allowed(tool_id: str, workspace_id: str | None) -> None:
    if not workspace_id:
        return
    workspace_tools = permissions(workspace_id).get("tools", {})
    if tool_id not in workspace_tools:
        return
    granted = str(workspace_tools.get(tool_id, {}).get("access") or "none")
    required = str(tool_policy(tool_id).get("required_access") or "full")
    if ACCESS_ORDER.get(granted, 0) < ACCESS_ORDER.get(required, 3):
        raise PermissionError(f"Workspace Zugriff fuer {tool_id} reicht nicht aus: {granted} < {required}")
