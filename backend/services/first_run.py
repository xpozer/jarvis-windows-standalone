from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib import request

import audit_log as audit
from config import DATA_DIR, OLLAMA_BASE, PROVIDER_CONFIG
from utils import read_json, write_json

FIRST_RUN_FILE = DATA_DIR / "first_run.json"

DEFAULT_STEPS = {
    "provider_choice": False,
    "microphone_test": False,
    "workspace_folder": False,
    "privacy_summary": False,
}

KNOWN_PROVIDERS = {"ollama", "openai", "anthropic", "groq", "gemini", "openrouter"}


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


def _ollama_reachable(timeout: float = 1.5) -> bool:
    url = OLLAMA_BASE.rstrip("/") + "/api/tags"
    try:
        with request.urlopen(url, timeout=timeout) as response:
            return 200 <= int(response.status) < 500
    except Exception:
        return False


def provider_readiness(provider: str | None = None) -> dict[str, Any]:
    provider_id = str(provider or load_state().get("provider") or "ollama").strip().lower()
    if provider_id not in KNOWN_PROVIDERS:
        provider_id = "ollama"

    if provider_id == "ollama":
        reachable = _ollama_reachable()
        return {
            "ok": True,
            "provider": "ollama",
            "mode": "local",
            "ready": reachable,
            "configured": True,
            "message": "Ollama is reachable." if reachable else "Ollama is not reachable yet.",
            "next_action": "Start Ollama or choose a cloud/hybrid provider." if not reachable else "Continue setup.",
            "secret_required": False,
            "base_url": OLLAMA_BASE,
        }

    config = PROVIDER_CONFIG.get(provider_id) or {}
    api_key = config.get("api_key")
    configured = bool(api_key)
    env_hint = {
        "openai": "OPENAI_API_KEY",
        "anthropic": "ANTHROPIC_API_KEY",
        "groq": "GROQ_API_KEY",
        "gemini": "GEMINI_API_KEY",
        "openrouter": "OPENROUTER_API_KEY",
    }.get(provider_id, "PROVIDER_API_KEY")
    return {
        "ok": True,
        "provider": provider_id,
        "mode": "cloud",
        "ready": configured,
        "configured": configured,
        "message": f"{provider_id} API key is configured." if configured else f"{provider_id} API key is not configured.",
        "next_action": "Continue setup." if configured else f"Set {env_hint} in your local environment or .env file.",
        "secret_required": True,
        "secret_env": env_hint,
    }


def microphone_readiness() -> dict[str, Any]:
    # Safe baseline: do not open or probe the microphone here. This is a readiness and safety state only.
    return {
        "ok": True,
        "ready": True,
        "mic_default_off": True,
        "push_to_talk_required": True,
        "message": "Microphone stays off by default. Real device testing belongs to the next voice readiness step.",
        "next_action": "Continue setup. Device probing will be added without enabling always-on listening.",
    }


def workspace_readiness(path: str | None = None) -> dict[str, Any]:
    raw_path = str(path or load_state().get("workspace_path") or "").strip()
    if not raw_path:
        return {
            "ok": True,
            "ready": False,
            "path": None,
            "exists": False,
            "writable": False,
            "message": "No workspace folder selected yet.",
            "next_action": "Select or type a local workspace folder.",
        }
    candidate = Path(raw_path).expanduser()
    exists = candidate.exists()
    is_dir = candidate.is_dir() if exists else False
    writable = False
    if exists and is_dir:
        try:
            writable = os.access(candidate, os.W_OK)
        except Exception:
            writable = False
    return {
        "ok": True,
        "ready": bool(exists and is_dir and writable),
        "path": str(candidate),
        "exists": exists,
        "is_dir": is_dir,
        "writable": writable,
        "message": "Workspace folder is ready." if exists and is_dir and writable else "Workspace folder is not ready yet.",
        "next_action": "Continue setup." if exists and is_dir and writable else "Create the folder or choose another writable local folder.",
    }


def readiness(provider: str | None = None, workspace_path: str | None = None) -> dict[str, Any]:
    return {
        "ok": True,
        "provider": provider_readiness(provider),
        "microphone": microphone_readiness(),
        "workspace": workspace_readiness(workspace_path),
        "privacy": default_state()["privacy"],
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
    if provider not in KNOWN_PROVIDERS:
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


# ── Wizard shims (routes/wizard.py API) ──────────────────────────────────────

_WIZARD_STEPS = ["welcome", "provider", "check", "privacy", "done"]


def get_wizard_state() -> dict[str, Any]:
    state = load_state()
    completed = bool(state.get("completed"))
    step_flags = state.get("steps", {})
    done_count = sum(1 for v in step_flags.values() if v)
    current_step = _WIZARD_STEPS[min(done_count, len(_WIZARD_STEPS) - 1)]
    return {
        "completed": completed,
        "current_step": current_step,
        "steps": _WIZARD_STEPS,
        "step_flags": step_flags,
        "state": state,
    }


def advance_step(step_id: str) -> dict[str, Any]:
    state = load_state()
    steps = state.get("steps", dict(DEFAULT_STEPS))
    # mark any matching step done
    if step_id in steps:
        steps[step_id] = True
    elif step_id == "done":
        return complete_setup({"steps": {k: True for k in steps}})
    state["steps"] = steps
    save_state(state)
    return get_wizard_state()


def reset_wizard() -> dict[str, Any]:
    return reset_setup()


def get_onboarding_status() -> dict[str, Any]:
    wizard = get_wizard_state()
    ready = readiness()
    return {
        "wizard": wizard,
        "readiness": ready,
        "setup_required": not wizard["completed"],
        "all_ready": wizard["completed"] and all(
            v.get("ready", False) for v in ready.values() if isinstance(v, dict)
        ),
    }
