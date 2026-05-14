from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config import DATA_DIR
from fastapi import HTTPException

SKILLS_FILE = DATA_DIR / "skills.json"

VALID_RISK_LEVELS = {"low", "medium", "high"}


def _load() -> list[dict]:
    if not SKILLS_FILE.exists():
        return []
    try:
        data = json.loads(SKILLS_FILE.read_text(encoding="utf-8"))
        if not isinstance(data, list):
            return []
        return [_normalize(s) for s in data]
    except Exception:
        return []


def _save(skills: list[dict]) -> None:
    SKILLS_FILE.write_text(
        json.dumps(skills, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def _normalize(skill: dict) -> dict:
    skill.setdefault("active", True)
    skill.setdefault("risk_level", "low")
    skill.setdefault("required_tools", [])
    skill.setdefault("triggers", [])
    skill.setdefault("description", "")
    return skill


def list_skills() -> list[dict]:
    return _load()


def get_skill(skill_id: str) -> dict | None:
    for skill in _load():
        if skill.get("id") == skill_id or skill.get("name") == skill_id:
            return skill
    return None


def toggle_skill(skill_id: str) -> dict:
    skills = _load()
    for skill in skills:
        if skill.get("id") == skill_id or skill.get("name") == skill_id:
            skill["active"] = not skill.get("active", True)
            _save(skills)
            return skill
    raise HTTPException(status_code=404, detail=f"Skill '{skill_id}' nicht gefunden")


def update_skill_meta(
    skill_id: str,
    *,
    risk_level: str | None = None,
    required_tools: list | None = None,
    triggers: list | None = None,
    description: str | None = None,
) -> dict:
    if risk_level is not None and risk_level not in VALID_RISK_LEVELS:
        raise HTTPException(
            status_code=422,
            detail=f"Ungültiges risk_level '{risk_level}'. Erlaubt: {sorted(VALID_RISK_LEVELS)}",
        )
    skills = _load()
    for skill in skills:
        if skill.get("id") == skill_id or skill.get("name") == skill_id:
            if risk_level is not None:
                skill["risk_level"] = risk_level
            if required_tools is not None:
                skill["required_tools"] = required_tools
            if triggers is not None:
                skill["triggers"] = triggers
            if description is not None:
                skill["description"] = description
            _save(skills)
            return skill
    raise HTTPException(status_code=404, detail=f"Skill '{skill_id}' nicht gefunden")


def test_trigger(skill_id: str, trigger: str) -> dict:
    skill = get_skill(skill_id)
    if skill is None:
        raise HTTPException(status_code=404, detail=f"Skill '{skill_id}' nicht gefunden")
    return {
        "ok": True,
        "skill_id": skill_id,
        "trigger": trigger,
        "match": trigger in skill.get("triggers", []),
        "active": skill.get("active", True),
        "risk_level": skill.get("risk_level", "low"),
        "note": "Kein Code wird ausgefuehrt. Nur Trigger-Validierung.",
    }


def create_skill(name: str, content: str) -> dict:
    skills = _load()
    item = _normalize(
        {
            "id": str(uuid.uuid4()),
            "name": name,
            "content": content,
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
    )
    skills.append(item)
    _save(skills)
    return item


def delete_skill(name: str) -> dict:
    skills = _load()
    new = [s for s in skills if s.get("name") != name and s.get("id") != name]
    _save(new)
    return {"deleted": len(skills) - len(new)}


def reload_skills() -> dict:
    return {"ok": True, "count": len(list_skills()), "message": "Skills neu geladen"}
