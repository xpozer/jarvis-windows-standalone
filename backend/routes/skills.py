from __future__ import annotations

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
from services import skill_compat, skill_manager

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


# --- B8 SkillCompat Endpoints ---


@router.get("/skills/compat/status")
def skill_compat_status():
    return skill_compat.status()


@router.get("/skills/compat/schema")
def skill_compat_schema():
    return {"ok": True, "schema": skill_compat.load_schema()}


@router.get("/skills/compat/installed")
def skill_compat_installed():
    return skill_compat.list_installed()


class SkillCompatInstallRequest(BaseModel):
    manifest: dict
    source: dict | None = None
    installed_path: str = ""


@router.post("/skills/compat/install")
def skill_compat_install(body: SkillCompatInstallRequest):
    result = skill_compat.validate_manifest_result(body.manifest)
    if not result.get("ok"):
        raise HTTPException(status_code=422, detail=result["error"])
    return skill_compat.install_manifest(
        body.manifest,
        source=body.source,
        installed_path=body.installed_path,
    )


class SkillCompatExecuteRequest(BaseModel):
    input: dict = Field(default_factory=dict)
    approval_id: str | None = None


@router.post("/skills/compat/{skill_id}/execute")
def skill_compat_execute(skill_id: str, body: SkillCompatExecuteRequest):
    result = skill_compat.execute_skill(skill_id, body.input, approval_id=body.approval_id)
    if result.get("error", {}).get("code") == "not_found":
        raise HTTPException(status_code=404, detail=result["error"])
    return result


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


@router.post("/skills/compat/{skill_id}/revoke")
def skill_compat_revoke(skill_id: str):
    result = skill_compat.revoke_skill(skill_id)
    if not result.get("ok"):
        code = (result.get("error") or {}).get("code", "")
        status_code = 404 if code == "not_found" else 409
        raise HTTPException(status_code=status_code, detail=result["error"])
    return result


@router.post("/skills/compat/{skill_id}/rollback")
def skill_compat_rollback(skill_id: str):
    result = skill_compat.rollback_skill(skill_id)
    if not result.get("ok"):
        code = (result.get("error") or {}).get("code", "")
        status_code = 404 if code == "not_found" else 409
        raise HTTPException(status_code=status_code, detail=result["error"])
    return result


@router.get("/skills/compat/{skill_id}/health")
def skill_compat_health(skill_id: str):
    result = skill_compat.get_skill_health(skill_id)
    if not result.get("ok"):
        raise HTTPException(status_code=404, detail=result.get("error"))
    return result


class SkillInstallFromUrlRequest(BaseModel):
    url: str = Field(min_length=1)
    checksum: str = ""
    catalog: str = "github"


@router.post("/skills/compat/install-from-url")
def skill_compat_install_from_url(body: SkillInstallFromUrlRequest):
    result = skill_compat.install_from_url(
        url=body.url,
        expected_checksum=body.checksum,
        catalog=body.catalog,
    )
    if not result.get("ok"):
        code = (result.get("error") or {}).get("code", "")
        status_code = 400 if code in ("invalid_url", "parse_failed", "no_manifest") else 422
        raise HTTPException(status_code=status_code, detail=result.get("error"))
    return result
