from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from services import skill_manager

router = APIRouter()


# --- bestehende Endpoints (rueckwaertskompatibel) ---

@router.get("/skills/list")
def skills_list():
    return {"skills": skill_manager.list_skills()}


@router.post("/skills/create")
async def skills_create(req: Request):
    body = await req.json()
    item = skill_manager.create_skill(
        name=body.get("name", "Skill"),
        content=body.get("content", ""),
    )
    return item


@router.delete("/skills/{name}")
def skills_delete(name: str):
    return skill_manager.delete_skill(name)


@router.post("/skills/reload")
def skills_reload():
    return skill_manager.reload_skills()


# --- neue W4 Endpoints ---

@router.get("/skills/{skill_id}")
def get_skill(skill_id: str):
    skill = skill_manager.get_skill(skill_id)
    if not skill:
        raise HTTPException(status_code=404, detail="Skill nicht gefunden")
    return {"ok": True, "skill": skill}


@router.patch("/skills/{skill_id}/toggle")
def toggle_skill(skill_id: str):
    skill = skill_manager.toggle_skill(skill_id)
    return {"ok": True, "skill": skill}


class SkillMetaUpdate(BaseModel):
    risk_level: str | None = None
    required_tools: list[str] | None = None
    triggers: list[str] | None = None
    description: str | None = None


@router.patch("/skills/{skill_id}/meta")
def update_skill_meta(skill_id: str, body: SkillMetaUpdate):
    skill = skill_manager.update_skill_meta(
        skill_id,
        risk_level=body.risk_level,
        required_tools=body.required_tools,
        triggers=body.triggers,
        description=body.description,
    )
    return {"ok": True, "skill": skill}


class TriggerTestRequest(BaseModel):
    trigger: str = Field(min_length=1)


@router.post("/skills/{skill_id}/test-trigger")
def test_trigger(skill_id: str, body: TriggerTestRequest):
    return skill_manager.test_trigger(skill_id, body.trigger)
