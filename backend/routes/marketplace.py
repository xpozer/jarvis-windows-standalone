from __future__ import annotations

from fastapi import APIRouter, HTTPException, UploadFile, File
from pydantic import BaseModel

from services.skill_marketplace import (
    list_installed,
    list_local_skills,
    install_from_zip,
    uninstall_skill,
    fetch_registry,
)

router = APIRouter(prefix="/api/marketplace", tags=["marketplace"])


@router.get("/skills")
def get_skills():
    """List all locally installed skills."""
    return {"skills": list_local_skills()}


@router.get("/registry")
async def get_registry():
    """Fetch remote skill registry index (cached)."""
    skills = await fetch_registry()
    return {"skills": skills, "source": "registry"}


@router.post("/install/zip")
async def install_zip(file: UploadFile = File(...)):
    """Install a skill from an uploaded ZIP file."""
    content = await file.read()
    if len(content) > 10 * 1024 * 1024:  # 10 MB limit
        raise HTTPException(413, "ZIP file too large (max 10 MB)")
    try:
        result = install_from_zip(content)
        return {"ok": True, **result}
    except (ValueError, Exception) as e:
        raise HTTPException(400, str(e))


@router.delete("/skills/{skill_id}")
def remove_skill(skill_id: str):
    """Uninstall a skill by ID."""
    if not uninstall_skill(skill_id):
        raise HTTPException(404, "Skill not found")
    return {"ok": True, "skill_id": skill_id}


@router.get("/skills/{skill_id}")
def get_skill_detail(skill_id: str):
    skills = list_local_skills()
    skill = next((s for s in skills if s["id"] == skill_id), None)
    if not skill:
        raise HTTPException(404, "Skill not found")
    return skill
