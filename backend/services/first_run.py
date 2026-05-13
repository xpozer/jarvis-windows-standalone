from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import audit_log as audit
from config import DATA_DIR
from utils import read_json, write_json

FIRST_RUN_FILE = DATA_DIR / "first_run.json"

DEFAULT_STEPS = {
    "provider_choice": False,
    "microphone_test": False,
    "workspace_folder": False,
    "privacy_summary": False,
}


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def default_state() -> dict[str, Any]:
    return {
        "completed": False,
        "completed_at": None,
        "updated_at": now_iso(),
        "mode": "local",
        "provider": "ollama",
        "model": None,
        "workspace_path": None,
        "steps": dict(DEFAULT_STEPS),
        "privacy": {
            "telemetry": False,
            "mic_default_off": True,
            "local_first": True,
            "requires_approval_for_side_effects": True,
        },
    }


def load_state() -> dict[str, Any]:
    data = read_json(FIRST_RUN_FILE, None)
    if not isinstance(data, dict):
        state = default_state()
        write_json(FIRST_RUN_FILE, state)
        return state
    state = default_state()
    state.update(data)
    steps = dict(DEFAULT_STEPS)
    if isinstance(data.get("steps"), dict):
        steps.update({key: bool(value) for key, value in data["steps"].items() if key in steps})
    state["steps"] = steps
    privacy = default_state()["privacy"]
    if isinstance(data.get("privacy"), dict):
        privacy.update(data["privacy"])
    state["privacy"] = privacy
    return state


def save_state(state: dict[str, Any]) -> dict[str, Any]:
    state["updated_at"] = now_iso()
    write_json(FIRST_RUN_FILE, state)
    return state


def setup_status() -> dict[str, Any]:
    state = load_state()
    return {
        "ok": True,
        "setup_required": not bool(state.get("completed")),
        "state": state,
        "next_steps": [key for key, done in state.get("steps", {}).items() if not done],
    }


def complete_setup(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    payload = payload or {}
    state = load_state()
    mode = str(payload.get("mode") or state.get("mode") or "local").strip().lower()
    provider = str(payload.get("provider") or state.get("provider") or "ollama").strip().lower()
    model = payload.get("model", state.get("model"))
    workspace_path = payload.get("workspace_path", state.get("workspace_path"))

    if mode not in {"local", "cloud", "hybrid"}:
        mode = "local"
    if not provider:
        provider = "ollama"

    steps = dict(DEFAULT_STEPS)
    if isinstance(payload.get("steps"), dict):
        steps.update({key: bool(value) for key, value in payload["steps"].items() if key in steps})
    else:
        steps = {key: True for key in steps}

    state.update(
        {
            "completed": True,
            "completed_at": now_iso(),
            "mode": mode,
            "provider": provider,
            "model": model,
            "workspace_path": workspace_path,
            "steps": steps,
        }
    )
    save_state(state)
    try:
        audit.log_action(
            "FirstRunCompleted",
            agent="system",
            result="ok",
            meta={
                "mode": mode,
                "provider": provider,
                "workspace_selected": bool(workspace_path),
                "telemetry": False,
                "mic_default_off": True,
            },
        )
    except Exception:
        pass
    return {"ok": True, "setup_required": False, "state": state}


def reset_setup() -> dict[str, Any]:
    state = default_state()
    write_json(FIRST_RUN_FILE, state)
    try:
        audit.log_action("FirstRunReset", agent="system", result="ok")
    except Exception:
        pass
    return {"ok": True, "setup_required": True, "state": state}
