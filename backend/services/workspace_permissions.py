"""B12 M2 — Per-workspace tool permission mode."""
from __future__ import annotations

from pathlib import Path

from utils import read_json, write_json

DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
_PERMS_FILE = DATA_DIR / "workspace_permissions.json"

_VALID_MODES = ("read", "write", "full")


def get_mode(workspace_id: str) -> str:
    """Return permission mode for a workspace. Defaults to 'full'."""
    perms = read_json(_PERMS_FILE, {})
    return perms.get(workspace_id, {}).get("mode", "full")


def set_mode(workspace_id: str, mode: str) -> dict[str, str]:
    if mode not in _VALID_MODES:
        raise ValueError(f"mode must be one of {_VALID_MODES}")
    perms = read_json(_PERMS_FILE, {})
    perms.setdefault(workspace_id, {})["mode"] = mode
    write_json(_PERMS_FILE, perms)
    return {"workspace_id": workspace_id, "mode": mode}


def can_use_tool(workspace_id: str, tool: dict) -> bool:
    """Return True if the tool is allowed in the workspace's permission mode."""
    mode = get_mode(workspace_id)
    if mode == "full":
        return True
    risk = tool.get("risk_level", "medium")
    if mode == "write":
        return risk in ("low", "medium")
    # read mode
    return risk == "low"
