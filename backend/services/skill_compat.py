from __future__ import annotations

import json
from contextlib import suppress
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

import audit_log as audit
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from config import DATA_DIR

SCHEMA_VERSION = "1.0"
SCHEMA_PATH = Path(__file__).resolve().parents[2] / "schemas" / "agentskills.schema.json"
SKILL_COMPAT_REGISTRY_FILE = DATA_DIR / "skill_compat_registry.json"

RiskLevel = Literal["low", "medium", "high"]


class SkillAuthor(BaseModel):
    model_config = ConfigDict(extra="allow")

    name: str = Field(min_length=1)
    url: str | None = None
    email: str | None = None


class SkillPermission(BaseModel):
    model_config = ConfigDict(extra="allow")

    name: str = Field(min_length=1)
    scope: str = Field(min_length=1)
    access: str = Field(min_length=1)
    required: bool = True
    reason: str = Field(min_length=1)


class SkillInput(BaseModel):
    model_config = ConfigDict(extra="allow")

    name: str = Field(min_length=1)
    type: str = Field(min_length=1)
    required: bool = True
    description: str = Field(min_length=1)
    default: Any | None = None
    enum: list[str] | None = None


class SkillOutput(BaseModel):
    model_config = ConfigDict(extra="allow")

    name: str = Field(min_length=1)
    type: str = Field(min_length=1)
    description: str = Field(min_length=1)


class SkillExample(BaseModel):
    model_config = ConfigDict(extra="allow")

    title: str = Field(min_length=1)
    input: dict[str, Any] = Field(default_factory=dict)
    output: dict[str, Any] = Field(default_factory=dict)


class SkillRuntime(BaseModel):
    model_config = ConfigDict(extra="allow")

    type: str = "python"
    entrypoint: str = Field(default="handler.py", min_length=1)
    timeout_seconds: int = Field(default=30, ge=1, le=300)
    max_stdout_kb: int = Field(default=256, ge=1, le=4096)
    network: bool = False
    allowed_paths: list[str] = Field(default_factory=list)


class SkillSource(BaseModel):
    model_config = ConfigDict(extra="allow")

    catalog: str = "local"
    url: str = ""
    checksum: str = ""
    installed_at: str | None = None


class SkillManifest(BaseModel):
    model_config = ConfigDict(extra="allow")

    schema_version: str = Field(min_length=1)
    name: str = Field(pattern=r"^[a-z0-9][a-z0-9-]{1,63}$")
    version: str = Field(min_length=1)
    description: str = Field(min_length=10)
    author: SkillAuthor
    license: str = Field(min_length=1)
    risk_level: RiskLevel | None = None
    permissions: list[SkillPermission] = Field(min_length=1)
    inputs: list[SkillInput] = Field(min_length=1)
    outputs: list[SkillOutput] = Field(min_length=1)
    examples: list[SkillExample] = Field(min_length=1)
    tags: list[str] = Field(min_length=1)
    runtime: SkillRuntime = Field(default_factory=SkillRuntime)


def now_iso() -> str:
    return datetime.now(UTC).isoformat()


def load_schema() -> dict[str, Any]:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def validate_manifest(data: dict[str, Any]) -> SkillManifest:
    return SkillManifest.model_validate(data)


def _issue_from_error(error: dict[str, Any]) -> dict[str, str]:
    loc = error.get("loc") or []
    field = ".".join(str(part) for part in loc) if loc else "manifest"
    return {"field": field, "message": str(error.get("msg") or "invalid value")}


def validate_manifest_result(data: dict[str, Any]) -> dict[str, Any]:
    try:
        manifest = validate_manifest(data)
    except ValidationError as exc:
        return {
            "ok": False,
            "error": {
                "code": "invalid_manifest",
                "message": "Skill manifest validation failed.",
                "issues": [_issue_from_error(error) for error in exc.errors()],
            },
        }
    return {"ok": True, "manifest": manifest.model_dump(mode="json")}


def risk_for_permission(permission: SkillPermission) -> RiskLevel:
    name = permission.name.lower()
    scope = permission.scope.lower()
    access = permission.access.lower()
    if name in {"network", "http"} or scope in {"internet", "external"}:
        return "high"
    if access in {"execute", "exec", "shell", "delete"}:
        return "high"
    if access in {"write", "append", "modify"}:
        return "medium"
    return "low"


def _risk_rank(risk: str) -> int:
    return {"low": 0, "medium": 1, "high": 2}.get(risk, 0)


def map_permissions(permissions: list[SkillPermission]) -> list[dict[str, Any]]:
    return [
        {
            "name": permission.name,
            "scope": permission.scope,
            "access": permission.access,
            "required": permission.required,
            "reason": permission.reason,
            "risk_level": risk_for_permission(permission),
        }
        for permission in permissions
    ]


def risk_for_manifest(manifest: SkillManifest) -> RiskLevel:
    declared = manifest.risk_level or "low"
    mapped = [risk_for_permission(permission) for permission in manifest.permissions]
    return max([declared, *mapped], key=_risk_rank)


def _load_registry() -> list[dict[str, Any]]:
    if not SKILL_COMPAT_REGISTRY_FILE.exists():
        return []
    try:
        data = json.loads(SKILL_COMPAT_REGISTRY_FILE.read_text(encoding="utf-8"))
    except Exception:
        return []
    return data if isinstance(data, list) else []


def _read_registry_for_health() -> tuple[list[dict[str, Any]], dict[str, Any] | None]:
    if not SKILL_COMPAT_REGISTRY_FILE.exists():
        return [], None
    try:
        data = json.loads(SKILL_COMPAT_REGISTRY_FILE.read_text(encoding="utf-8"))
    except Exception as exc:
        return [], {
            "code": "invalid_registry",
            "message": "SkillCompat registry could not be read as JSON.",
            "details": str(exc),
        }
    if not isinstance(data, list):
        return [], {
            "code": "invalid_registry",
            "message": "SkillCompat registry must contain a list of installed skills.",
        }
    return [item for item in data if isinstance(item, dict)], None


def registry_health_check() -> dict[str, Any]:
    skills, registry_error = _read_registry_for_health()
    if registry_error:
        return {
            "ok": False,
            "status": "attention",
            "installed_count": 0,
            "malformed_count": 1,
            "error": "SkillCompat registry is malformed",
            "issues": [registry_error],
            "next_steps": [
                "Reinstall or revoke the affected SkillCompat entry.",
                "Run diagnostics again after the registry has been repaired.",
            ],
        }

    issues: list[dict[str, Any]] = []
    for index, skill in enumerate(skills):
        skill_id = str(skill.get("id") or f"registry[{index}]")
        manifest = skill.get("manifest")
        if not isinstance(manifest, dict):
            issues.append(
                {
                    "id": skill_id,
                    "code": "missing_manifest",
                    "message": "Installed skill entry has no manifest object.",
                    "issues": [{"field": "manifest", "message": "field required"}],
                }
            )
            continue
        result = validate_manifest_result(manifest)
        if result.get("ok") is False:
            error = result.get("error") if isinstance(result.get("error"), dict) else {}
            issues.append(
                {
                    "id": skill_id,
                    "code": str(error.get("code") or "invalid_manifest"),
                    "message": str(error.get("message") or "Skill manifest validation failed."),
                    "issues": error.get("issues") or [],
                }
            )

    malformed_count = len(issues)
    error = (
        f"{malformed_count} malformed installed skill manifest"
        if malformed_count == 1
        else f"{malformed_count} malformed installed skill manifests"
    )
    return {
        "ok": malformed_count == 0,
        "status": "ok" if malformed_count == 0 else "attention",
        "installed_count": len(skills),
        "malformed_count": malformed_count,
        "error": "" if malformed_count == 0 else error,
        "issues": issues,
        "next_steps": (
            []
            if malformed_count == 0
            else [
                "Reinstall or revoke the affected SkillCompat entry.",
                "Run diagnostics again after the registry has been repaired.",
            ]
        ),
    }


def _save_registry(skills: list[dict[str, Any]]) -> None:
    SKILL_COMPAT_REGISTRY_FILE.parent.mkdir(parents=True, exist_ok=True)
    SKILL_COMPAT_REGISTRY_FILE.write_text(
        json.dumps(skills, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def list_installed() -> dict[str, Any]:
    skills = _load_registry()
    return {"ok": True, "count": len(skills), "skills": skills}


def install_manifest(
    manifest_data: dict[str, Any],
    source: dict[str, Any] | None = None,
    *,
    installed_path: str = "",
) -> dict[str, Any]:
    manifest = validate_manifest(manifest_data)
    installed_at = now_iso()
    source_model = SkillSource.model_validate(source or {})
    source_payload = source_model.model_dump(mode="json")
    source_payload["installed_at"] = installed_at
    risk_level = risk_for_manifest(manifest)
    skill_id = f"{manifest.name}@{manifest.version}"
    installed = {
        "id": skill_id,
        "status": "installed",
        "risk_level": risk_level,
        "installed_path": installed_path,
        "installed_at": installed_at,
        "revoked_at": None,
        "manifest": manifest.model_dump(mode="json"),
        "permissions": map_permissions(manifest.permissions),
        "source": source_payload,
    }
    skills = [skill for skill in _load_registry() if skill.get("id") != skill_id]
    skills.append(installed)
    _save_registry(skills)
    with suppress(Exception):
        audit.log_action(
            "SkillInstalled",
            agent="skill_compat",
            tool="skills.compat.install",
            risk_level=risk_level,
            result=skill_id,
            details={
                "skill_id": skill_id,
                "skill_name": manifest.name,
                "version": manifest.version,
                "source_url": source_payload.get("url", ""),
                "checksum": source_payload.get("checksum", ""),
                "permissions": installed["permissions"],
            },
        )
    return {"ok": True, "skill": installed}


def status() -> dict[str, Any]:
    installed = list_installed()
    return {
        "ok": True,
        "schema_version": SCHEMA_VERSION,
        "installed_count": installed["count"],
        "registry_file": str(SKILL_COMPAT_REGISTRY_FILE),
    }
