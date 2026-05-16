from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import urllib.request
import zipfile
from contextlib import suppress
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Literal

import audit_log as audit
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from config import DATA_DIR
from services import approval_center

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


def revoke_skill(skill_id: str) -> dict[str, Any]:
    skills = _load_registry()
    for skill in skills:
        if skill.get("id") == skill_id:
            if skill.get("status") == "revoked":
                return {"ok": False, "error": {"code": "already_revoked", "message": f"Skill '{skill_id}' is already revoked."}}
            skill["status"] = "revoked"
            skill["revoked_at"] = now_iso()
            _save_registry(skills)
            with suppress(Exception):
                audit.log_action(
                    "SkillRevoked",
                    agent="skill_compat",
                    tool="skills.compat.revoke",
                    risk_level=str(skill.get("risk_level") or "low"),
                    result=skill_id,
                    details={"skill_id": skill_id, "revoked_at": skill["revoked_at"]},
                )
            return {"ok": True, "skill": skill}
    return _blocked("not_found", f"Skill '{skill_id}' is not installed.")


def rollback_skill(skill_id: str) -> dict[str, Any]:
    """Restore a revoked skill to 'installed' status (simple rollback — re-enables the skill)."""
    skills = _load_registry()
    for skill in skills:
        if skill.get("id") == skill_id:
            if skill.get("status") != "revoked":
                return {"ok": False, "error": {"code": "not_revoked", "message": f"Skill '{skill_id}' is not revoked."}}
            skill["status"] = "installed"
            skill["revoked_at"] = None
            _save_registry(skills)
            with suppress(Exception):
                audit.log_action(
                    "SkillRolledBack",
                    agent="skill_compat",
                    tool="skills.compat.rollback",
                    risk_level=str(skill.get("risk_level") or "low"),
                    result=skill_id,
                    details={"skill_id": skill_id},
                )
            return {"ok": True, "skill": skill}
    return _blocked("not_found", f"Skill '{skill_id}' is not installed.")


def get_skill_health(skill_id: str) -> dict[str, Any]:
    """Check health of an installed skill: path exists, entrypoint exists, status."""
    skill = _find_installed(skill_id)
    if not skill:
        return {"ok": False, "error": {"code": "not_found", "message": f"Skill '{skill_id}' not found."}}

    status = skill.get("status", "unknown")
    installed_path = str(skill.get("installed_path") or "")
    runtime = skill.get("manifest", {}).get("runtime") or {}
    entrypoint = str(runtime.get("entrypoint") or "handler.py")

    root = Path(installed_path).expanduser().resolve() if installed_path else None
    path_ok = bool(root and root.exists() and root.is_dir())
    entry_ok = bool(root and (root / entrypoint).exists()) if path_ok else False

    checks = [
        {"check": "status", "ok": status == "installed", "detail": status},
        {"check": "installed_path", "ok": path_ok, "detail": installed_path or "(empty)"},
        {"check": "entrypoint", "ok": entry_ok, "detail": entrypoint},
    ]
    all_ok = all(c["ok"] for c in checks)
    health = "ok" if all_ok else ("revoked" if status == "revoked" else "degraded")
    return {"ok": True, "skill_id": skill_id, "health": health, "checks": checks, "skill": skill}


SKILLS_INSTALL_DIR = DATA_DIR / "installed_skills"


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _fetch_url(url: str, timeout: int = 15) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "JARVIS-SkillCompat/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _parse_manifest_bytes(data: bytes, filename: str) -> dict[str, Any]:
    text = data.decode("utf-8", errors="replace")
    if filename.endswith(".json"):
        return json.loads(text)
    try:
        import yaml  # type: ignore
        return yaml.safe_load(text)
    except ImportError:
        pass
    # minimal YAML fallback: just parse JSON-compatible subset
    return json.loads(text)


def install_from_url(
    url: str,
    expected_checksum: str = "",
    catalog: str = "github",
) -> dict[str, Any]:
    """Download a skill from a URL, verify checksum, and install it.

    Supports:
    - Direct skill.yml / skill.json URLs
    - ZIP archives containing skill.yml at root
    """
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        return _blocked("invalid_url", "URL must start with http:// or https://")

    try:
        raw = _fetch_url(url)
    except Exception as exc:
        return _blocked("fetch_failed", f"Could not download skill: {exc}")

    actual_checksum = _sha256(raw)
    if expected_checksum:
        if actual_checksum != expected_checksum.lower().strip():
            return _blocked(
                "checksum_mismatch",
                f"Checksum mismatch. Expected {expected_checksum}, got {actual_checksum}.",
            )

    # Determine if it's a ZIP or a manifest file
    filename = url.split("?")[0].split("/")[-1] or "skill.yml"
    manifest_data: dict[str, Any] | None = None
    install_path_str = ""

    if filename.endswith(".zip") or raw[:2] == b"PK":
        # ZIP archive
        SKILLS_INSTALL_DIR.mkdir(parents=True, exist_ok=True)
        import io
        try:
            with zipfile.ZipFile(io.BytesIO(raw)) as zf:
                names = zf.namelist()
                manifest_name = next(
                    (n for n in names if n.endswith("skill.yml") or n.endswith("skill.json")),
                    None,
                )
                if not manifest_name:
                    return _blocked("no_manifest", "ZIP contains no skill.yml or skill.json.")
                manifest_bytes = zf.read(manifest_name)
                manifest_data = _parse_manifest_bytes(manifest_bytes, manifest_name)
                skill_name = str(manifest_data.get("name") or "unknown")
                target_dir = SKILLS_INSTALL_DIR / skill_name
                target_dir.mkdir(parents=True, exist_ok=True)
                zf.extractall(target_dir)
                install_path_str = str(target_dir)
        except zipfile.BadZipFile as exc:
            return _blocked("bad_zip", f"Invalid ZIP archive: {exc}")
    else:
        # Direct manifest file
        try:
            manifest_data = _parse_manifest_bytes(raw, filename)
        except Exception as exc:
            return _blocked("parse_failed", f"Could not parse manifest: {exc}")

    if manifest_data is None:
        return _blocked("no_manifest", "Could not extract manifest.")

    source = {"catalog": catalog, "url": url, "checksum": actual_checksum}
    result = install_manifest(manifest_data, source=source, installed_path=install_path_str)
    if result.get("ok"):
        result["checksum"] = actual_checksum
    return result


def status() -> dict[str, Any]:
    installed = list_installed()
    return {
        "ok": True,
        "schema_version": SCHEMA_VERSION,
        "installed_count": installed["count"],
        "registry_file": str(SKILL_COMPAT_REGISTRY_FILE),
    }


def execute_skill(
    skill_id: str,
    payload: dict[str, Any] | None = None,
    *,
    approval_id: str | None = None,
) -> dict[str, Any]:
    skill = _find_installed(skill_id)
    if not skill:
        return _blocked("not_found", f"Skill '{skill_id}' is not installed.")
    if skill.get("status") != "installed":
        return _blocked("not_installed", f"Skill '{skill_id}' is not executable.")

    risk_level = str(skill.get("risk_level") or "low")
    if _risk_rank(risk_level) >= _risk_rank("medium"):
        approval = _ensure_execution_approval(skill, payload or {}, approval_id)
        if approval.get("status") != "approved":
            return approval

    runtime = skill.get("manifest", {}).get("runtime") or {}
    if str(runtime.get("type") or "python").lower() != "python":
        return _blocked("unsupported_runtime", "Only python SkillCompat runtimes are supported.")

    root = Path(str(skill.get("installed_path") or "")).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        return _blocked("missing_path", "Installed skill path does not exist.")

    entrypoint = str(runtime.get("entrypoint") or "handler.py")
    entry = (root / entrypoint).resolve()
    path_error = _validate_entrypoint(root, entry, runtime)
    if path_error:
        return path_error

    timeout_seconds = int(runtime.get("timeout_seconds") or 30)
    stdout_limit = int(runtime.get("max_stdout_kb") or 256) * 1024
    stdin = json.dumps(payload or {}, ensure_ascii=False)
    sandbox = {
        "cwd": str(root),
        "entrypoint": str(entry.relative_to(root)),
        "timeout_seconds": timeout_seconds,
        "stdout_limit_bytes": stdout_limit,
        "network": bool(runtime.get("network", False)),
    }

    try:
        completed = subprocess.run(
            [sys.executable, str(entry)],
            input=stdin,
            text=True,
            cwd=str(root),
            capture_output=True,
            timeout=timeout_seconds,
            env=_sanitized_env(),
            shell=False,
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        result = {
            "ok": False,
            "status": "failed",
            "error": {"code": "timeout", "message": f"Skill timed out after {timeout_seconds}s."},
            "stdout": _limit_text(exc.stdout or "", stdout_limit),
            "stderr": _limit_text(exc.stderr or "", stdout_limit),
            "sandbox": sandbox,
        }
        _audit_execution("SkillFailed", skill, result, risk_level)
        return result
    except Exception as exc:
        result = _failed("execution_error", str(exc), sandbox=sandbox)
        _audit_execution("SkillFailed", skill, result, risk_level)
        return result

    stdout = _limit_text(completed.stdout or "", stdout_limit)
    stderr = _limit_text(completed.stderr or "", stdout_limit)
    stdout_json = _parse_stdout_json(stdout)
    ok = completed.returncode == 0
    result = {
        "ok": ok,
        "status": "executed" if ok else "failed",
        "returncode": completed.returncode,
        "stdout": stdout,
        "stderr": stderr,
        "stdout_truncated": len(completed.stdout or "") > stdout_limit,
        "stderr_truncated": len(completed.stderr or "") > stdout_limit,
        "stdout_json": stdout_json,
        "sandbox": sandbox,
    }
    _audit_execution("SkillExecuted" if ok else "SkillFailed", skill, result, risk_level)
    return result


def _find_installed(skill_id: str) -> dict[str, Any] | None:
    return next((skill for skill in _load_registry() if skill.get("id") == skill_id), None)


def _ensure_execution_approval(
    skill: dict[str, Any],
    payload: dict[str, Any],
    approval_id: str | None,
) -> dict[str, Any]:
    risk_level = str(skill.get("risk_level") or "medium")
    skill_id = str(skill.get("id") or "skill")
    if approval_id:
        approval_result = approval_center.get_approval(approval_id)
        approval = approval_result.get("approval") if approval_result.get("ok") else None
        if approval and approval.get("status") == "approved":
            return {"ok": True, "status": "approved", "approval": approval}
        return {
            "ok": False,
            "status": "blocked",
            "approval_required": True,
            "error": {
                "code": "approval_not_approved",
                "message": "Skill execution approval is not approved.",
            },
            "approval": approval,
        }

    approval_result = approval_center.request_approval(
        title=f"Execute SkillCompat skill {skill_id}",
        description="Medium and high-risk compatible skills require explicit approval before execution.",
        risk_level=risk_level,
        action_type="skill_compat.execute",
        payload={"skill_id": skill_id, "input": payload},
        source="skill_compat",
    )
    return {
        "ok": True,
        "status": "pending_approval",
        "approval_required": True,
        "approval": approval_result.get("approval"),
    }


def _validate_entrypoint(
    root: Path,
    entry: Path,
    runtime: dict[str, Any],
) -> dict[str, Any] | None:
    try:
        entry.relative_to(root)
    except ValueError:
        return _blocked("denied_path", "Skill entrypoint must stay inside installed_path.")
    if not entry.exists() or not entry.is_file():
        return _blocked("missing_entrypoint", "Skill entrypoint does not exist.")

    allowed_paths = [
        Path(path).expanduser().resolve() for path in runtime.get("allowed_paths") or []
    ]
    if not allowed_paths:
        allowed_paths = [root]
    if not any(
        _is_relative_to(entry, allowed) and _is_relative_to(root, allowed)
        for allowed in allowed_paths
    ):
        return _blocked("denied_path", "Skill path is outside the runtime filesystem allowlist.")
    return None


def _is_relative_to(path: Path, parent: Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def _sanitized_env() -> dict[str, str]:
    env = {
        "PYTHONIOENCODING": "utf-8",
        "PYTHONUTF8": "1",
        "NO_COLOR": "1",
    }
    if os.name == "nt":
        for key in ("SystemRoot", "WINDIR", "TEMP", "TMP"):
            if os.environ.get(key):
                env[key] = os.environ[key]
    return env


def _limit_text(value: str, limit: int) -> str:
    if len(value) <= limit:
        return value
    return value[:limit]


def _parse_stdout_json(stdout: str) -> Any | None:
    text = stdout.strip()
    if not text:
        return None
    with suppress(Exception):
        return json.loads(text.splitlines()[-1])
    return None


def _blocked(code: str, message: str) -> dict[str, Any]:
    return {"ok": False, "status": "blocked", "error": {"code": code, "message": message}}


def _failed(code: str, message: str, *, sandbox: dict[str, Any]) -> dict[str, Any]:
    return {
        "ok": False,
        "status": "failed",
        "error": {"code": code, "message": message},
        "sandbox": sandbox,
    }


def _audit_execution(
    event: str, skill: dict[str, Any], result: dict[str, Any], risk_level: str
) -> None:
    with suppress(Exception):
        audit.log_action(
            event,
            agent="skill_compat",
            tool=str(skill.get("id") or "skill"),
            risk_level=risk_level,
            result=result.get("status") or "",
            details={
                "skill_id": skill.get("id"),
                "returncode": result.get("returncode"),
                "error": result.get("error"),
            },
        )
