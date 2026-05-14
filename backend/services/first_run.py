"""B10.8 — First-run wizard state management."""
from __future__ import annotations

from config import SETTINGS_FILE
from services.doctor import run_checks
from utils import read_json, write_json

WIZARD_STEPS = [
    {"id": "welcome",   "label": "Willkommen",          "required": False},
    {"id": "provider",  "label": "Modell wählen",        "required": True},
    {"id": "check",     "label": "System-Check",         "required": True},
    {"id": "privacy",   "label": "Datenschutz",          "required": True},
    {"id": "done",      "label": "Fertig",               "required": False},
]


def get_wizard_state() -> dict:
    settings = read_json(SETTINGS_FILE, {})
    completed = settings.get("wizard_completed", False)
    completed_steps = settings.get("wizard_steps_done", [])
    return {
        "completed": completed,
        "current_step": settings.get("wizard_current_step", "welcome"),
        "completed_steps": completed_steps,
        "steps": WIZARD_STEPS,
    }


def advance_step(step_id: str) -> dict:
    settings = read_json(SETTINGS_FILE, {})
    done = settings.get("wizard_steps_done", [])
    if step_id not in done:
        done.append(step_id)
    settings["wizard_steps_done"] = done

    step_ids = [s["id"] for s in WIZARD_STEPS]
    current_idx = step_ids.index(step_id) if step_id in step_ids else -1
    next_step = step_ids[current_idx + 1] if current_idx + 1 < len(step_ids) else "done"
    settings["wizard_current_step"] = next_step

    if next_step == "done" or step_id == "done":
        settings["wizard_completed"] = True

    write_json(SETTINGS_FILE, settings)
    return get_wizard_state()


def reset_wizard() -> dict:
    settings = read_json(SETTINGS_FILE, {})
    settings["wizard_completed"] = False
    settings["wizard_steps_done"] = []
    settings["wizard_current_step"] = "welcome"
    write_json(SETTINGS_FILE, settings)
    return get_wizard_state()


def get_onboarding_status() -> dict:
    wizard = get_wizard_state()
    check = run_checks()
    return {
        "wizard": wizard,
        "system_ok": check["status"] == "ok",
        "issues": check["failed_count"],
        "fixes_needed": check["fixes"],
        "ready": wizard["completed"] and check["status"] == "ok",
    }
