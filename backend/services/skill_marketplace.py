from __future__ import annotations

import json
import shutil
import tempfile
import zipfile
from pathlib import Path
from typing import Any

from config import DATA_DIR
from utils import log, read_json, write_json

SKILLS_DIR = Path(__file__).parent.parent / "jarvis_skills"
MARKETPLACE_CACHE = DATA_DIR / "marketplace_cache.json"
INSTALLED_FILE = DATA_DIR / "installed_skills.json"

GITHUB_REGISTRY_URL = "https://raw.githubusercontent.com/xpozer/jarvis-skills-registry/main/index.json"


def _load_installed() -> dict:
    return read_json(INSTALLED_FILE, {})


def _save_installed(data: dict) -> None:
    write_json(INSTALLED_FILE, data)


def list_installed() -> list[dict]:
    installed = _load_installed()
    result = []
    for skill_id, meta in installed.items():
        skill_path = SKILLS_DIR / skill_id / "SKILL.md"
        result.append({
            "id": skill_id,
            "name": meta.get("name", skill_id),
            "version": meta.get("version", "?"),
            "installed_at": meta.get("installed_at"),
            "has_skill_md": skill_path.exists(),
        })
    return result


def list_local_skills() -> list[dict]:
    """Scan jarvis_skills/ directory for installed skill folders."""
    skills = []
    if not SKILLS_DIR.exists():
        return skills
    for item in sorted(SKILLS_DIR.iterdir()):
        if not item.is_dir():
            continue
        manifest_path = item / "skill.json"
        skill_md_path = item / "SKILL.md"
        manifest: dict = {}
        if manifest_path.exists():
            try:
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            except Exception:
                pass
        skills.append({
            "id": item.name,
            "name": manifest.get("name", item.name),
            "version": manifest.get("version", "?"),
            "description": manifest.get("description", ""),
            "risk": manifest.get("risk_level", "low"),
            "has_manifest": manifest_path.exists(),
            "has_skill_md": skill_md_path.exists(),
        })
    return skills


def install_from_zip(zip_bytes: bytes) -> dict:
    """Install a skill from a ZIP file. Expects a top-level folder with skill.json."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        zip_path = tmp_path / "skill.zip"
        zip_path.write_bytes(zip_bytes)

        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(tmp_path / "extracted")

        extracted = tmp_path / "extracted"
        # find the top-level folder
        candidates = [d for d in extracted.iterdir() if d.is_dir()]
        if not candidates:
            raise ValueError("ZIP contains no top-level directory")
        skill_dir = candidates[0]

        manifest_path = skill_dir / "skill.json"
        if not manifest_path.exists():
            raise ValueError("ZIP missing skill.json in top-level directory")

        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        skill_id = manifest.get("id") or skill_dir.name
        if not skill_id:
            raise ValueError("skill.json has no 'id' field")

        dest = SKILLS_DIR / skill_id
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(skill_dir, dest)

        installed = _load_installed()
        from datetime import datetime
        installed[skill_id] = {
            "name": manifest.get("name", skill_id),
            "version": manifest.get("version", "?"),
            "installed_at": datetime.utcnow().isoformat(),
            "source": "zip",
        }
        _save_installed(installed)
        log("INFO", "marketplace.install", skill_id=skill_id, source="zip")
        return {"skill_id": skill_id, "name": manifest.get("name", skill_id), "version": manifest.get("version", "?")}


def uninstall_skill(skill_id: str) -> bool:
    dest = SKILLS_DIR / skill_id
    if not dest.exists():
        return False
    shutil.rmtree(dest)
    installed = _load_installed()
    installed.pop(skill_id, None)
    _save_installed(installed)
    log("INFO", "marketplace.uninstall", skill_id=skill_id)
    return True


async def fetch_registry() -> list[dict]:
    """Fetch the remote skill registry index (best-effort)."""
    try:
        import httpx
        async with httpx.AsyncClient(timeout=8) as client:
            r = await client.get(GITHUB_REGISTRY_URL)
            if r.status_code == 200:
                data = r.json()
                write_json(MARKETPLACE_CACHE, data)
                return data.get("skills", [])
    except Exception as e:
        log("WARN", "marketplace.registry.fetch_failed", error=str(e))
    cached = read_json(MARKETPLACE_CACHE, {})
    return cached.get("skills", [])
