"""B10.5 — Permission profiles: conservative, normal, power."""
from __future__ import annotations

from config import PERMISSIONS_FILE, SETTINGS_FILE
from utils import read_json, write_json

PROFILES = {
    "conservative": {
        "auto_approve_risk": [],
        "require_confirm_risk": ["low", "medium", "high"],
        "description_de": "Jede Aktion muss bestätigt werden.",
        "description_en": "Every action requires confirmation.",
    },
    "normal": {
        "auto_approve_risk": ["low"],
        "require_confirm_risk": ["medium", "high"],
        "description_de": "Niedrige Risiken werden automatisch genehmigt.",
        "description_en": "Low-risk actions are auto-approved.",
    },
    "power": {
        "auto_approve_risk": ["low", "medium"],
        "require_confirm_risk": ["high"],
        "description_de": "Nur hohe Risiken erfordern Bestätigung.",
        "description_en": "Only high-risk actions require confirmation.",
    },
}


def get_profile() -> dict:
    settings = read_json(SETTINGS_FILE, {})
    name = settings.get("permission_profile", "normal")
    profile = PROFILES.get(name, PROFILES["normal"])
    return {"name": name, "profile": profile, "available": list(PROFILES.keys())}


def set_profile(name: str) -> dict:
    if name not in PROFILES:
        raise ValueError(f"Ungültiges Profil: {name}. Erlaubt: {list(PROFILES.keys())}")
    settings = read_json(SETTINGS_FILE, {})
    settings["permission_profile"] = name
    write_json(SETTINGS_FILE, settings)
    return get_profile()


def should_auto_approve(risk_level: str) -> bool:
    profile = get_profile()
    return risk_level in profile["profile"]["auto_approve_risk"]


def get_permission_history(limit: int = 50) -> list:
    data = read_json(PERMISSIONS_FILE, [])
    if isinstance(data, list):
        return data[-limit:]
    return []


def log_permission_decision(action_id: str, risk_level: str, decision: str, reason: str = "") -> None:
    from config import now_iso  # avoid circular import
    from datetime import datetime
    history = read_json(PERMISSIONS_FILE, [])
    if not isinstance(history, list):
        history = []
    history.append({
        "action_id": action_id,
        "risk_level": risk_level,
        "decision": decision,
        "reason": reason,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
    })
    if len(history) > 500:
        history = history[-500:]
    write_json(PERMISSIONS_FILE, history)
