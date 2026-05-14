from __future__ import annotations

import os
from datetime import datetime
from typing import Any

from config import DATA_DIR, PROVIDER_CONFIG
from utils import read_json, write_json

VAULT_FILE = DATA_DIR / "credential_vault.json"

DEFAULT_TOOL_POLICIES: list[dict[str, Any]] = [
    {
        "id": "filesystem.read_text",
        "category": "filesystem",
        "risk_level": "low",
        "requires_approval": False,
        "workspace_scope": "current",
        "enabled": True,
        "note": "Read-only Dateiinhalt fuer erlaubte lokale Arbeitsbereiche.",
    },
    {
        "id": "filesystem.write_text",
        "category": "filesystem",
        "risk_level": "high",
        "requires_approval": True,
        "workspace_scope": "current",
        "enabled": True,
        "note": "Schreibzugriff nur nach sichtbarer Freigabe.",
    },
    {
        "id": "email.create_draft",
        "category": "communication",
        "risk_level": "high",
        "requires_approval": True,
        "workspace_scope": "current",
        "enabled": True,
        "note": "Erstellt Entwuerfe, sendet aber nicht automatisch.",
    },
    {
        "id": "calendar.create_draft",
        "category": "calendar",
        "risk_level": "high",
        "requires_approval": True,
        "workspace_scope": "current",
        "enabled": True,
        "note": "Bereitet Kalendereintraege vor, ohne sie blind zu veroeffentlichen.",
    },
    {
        "id": "desktop.click",
        "category": "desktop",
        "risk_level": "high",
        "requires_approval": True,
        "workspace_scope": "local_device",
        "enabled": True,
        "note": "Desktop Steuerung bleibt approval-gated.",
    },
    {
        "id": "desktop.type_text",
        "category": "desktop",
        "risk_level": "high",
        "requires_approval": True,
        "workspace_scope": "local_device",
        "enabled": True,
        "note": "Texteingabe am Desktop bleibt approval-gated.",
    },
]

DEFAULT_WORKSPACE_POLICIES: list[dict[str, Any]] = [
    {
        "workspace_id": "default",
        "label": "Default Workspace",
        "access_level": "local_only",
        "allowed_provider_ids": ["ollama"],
        "allowed_tool_categories": ["filesystem", "diagnostics", "memory", "runbooks"],
        "notes": "Sicherer Standard ohne Cloud Provider.",
    }
]


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _provider_secret_env(provider_id: str) -> str | None:
    mapping = {
        "anthropic": "ANTHROPIC_API_KEY",
        "openai": "OPENAI_API_KEY",
        "groq": "GROQ_API_KEY",
        "gemini": "GEMINI_API_KEY",
        "openrouter": "OPENROUTER_API_KEY",
    }
    return mapping.get(provider_id)


def _provider_entries() -> list[dict[str, Any]]:
    providers: list[dict[str, Any]] = []
    for provider_id, cfg in sorted(PROVIDER_CONFIG.items()):
        env_var = _provider_secret_env(provider_id)
        has_key = bool(cfg.get("api_key")) if env_var else provider_id == "ollama"
        providers.append(
            {
                "id": provider_id,
                "enabled": provider_id == "ollama" or has_key,
                "local_first": provider_id == "ollama",
                "secret_env": env_var,
                "secret_configured": has_key,
                "secret_value_visible": False,
                "base_url": cfg.get("base_url"),
                "auth_header": cfg.get("auth_header"),
                "risk_level": "low" if provider_id == "ollama" else "medium",
                "notes": "lokaler Provider" if provider_id == "ollama" else "externer Provider, nur mit bewusst gesetztem API Key",
            }
        )
    return providers


def default_vault() -> dict[str, Any]:
    return {
        "version": 1,
        "updated_at": _now(),
        "mode": "metadata_only",
        "description": "Credential Vault MVP speichert keine Secret Werte. Es zeigt Provider Status, Tool Rechte und Workspace Zugriff sichtbar an.",
        "providers": _provider_entries(),
        "tool_policies": DEFAULT_TOOL_POLICIES,
        "workspace_policies": DEFAULT_WORKSPACE_POLICIES,
    }


def load_vault() -> dict[str, Any]:
    data = read_json(VAULT_FILE, default_vault())
    if not isinstance(data, dict):
        data = default_vault()
    data.setdefault("version", 1)
    data.setdefault("mode", "metadata_only")
    data["providers"] = _merge_provider_runtime(data.get("providers"))
    data.setdefault("tool_policies", DEFAULT_TOOL_POLICIES)
    data.setdefault("workspace_policies", DEFAULT_WORKSPACE_POLICIES)
    data.setdefault("updated_at", _now())
    return data


def save_vault(data: dict[str, Any]) -> dict[str, Any]:
    safe = dict(data)
    safe["updated_at"] = _now()
    for provider in safe.get("providers", []):
        if isinstance(provider, dict):
            provider.pop("api_key", None)
            provider.pop("secret", None)
            provider["secret_value_visible"] = False
    write_json(VAULT_FILE, safe)
    return safe


def ensure_vault() -> dict[str, Any]:
    data = load_vault()
    if not VAULT_FILE.exists():
        save_vault(data)
    return data


def _merge_provider_runtime(saved: Any) -> list[dict[str, Any]]:
    runtime = {item["id"]: item for item in _provider_entries()}
    if isinstance(saved, list):
        for item in saved:
            if not isinstance(item, dict):
                continue
            provider_id = str(item.get("id") or "").strip()
            if provider_id not in runtime:
                continue
            runtime[provider_id] = {**item, **runtime[provider_id], "secret_value_visible": False}
    return list(runtime.values())


def vault_status() -> dict[str, Any]:
    vault = ensure_vault()
    providers = vault.get("providers", []) if isinstance(vault.get("providers"), list) else []
    tool_policies = vault.get("tool_policies", []) if isinstance(vault.get("tool_policies"), list) else []
    workspaces = vault.get("workspace_policies", []) if isinstance(vault.get("workspace_policies"), list) else []
    return {
        "ok": True,
        "vault_file": str(VAULT_FILE),
        "mode": vault.get("mode", "metadata_only"),
        "updated_at": vault.get("updated_at"),
        "secrets_stored": False,
        "providers_total": len(providers),
        "providers_configured": len([p for p in providers if p.get("secret_configured") or p.get("id") == "ollama"]),
        "approval_required_tools": len([t for t in tool_policies if t.get("requires_approval")]),
        "workspaces_total": len(workspaces),
        "summary": "Credential Vault aktiv. Secret Werte werden nicht gespeichert oder ausgegeben.",
    }


def vault_payload() -> dict[str, Any]:
    vault = ensure_vault()
    return {"ok": True, "status": vault_status(), "vault": vault}


def provider_payload() -> dict[str, Any]:
    vault = ensure_vault()
    return {"ok": True, "providers": vault.get("providers", [])}


def tool_policy_payload() -> dict[str, Any]:
    vault = ensure_vault()
    return {"ok": True, "tool_policies": vault.get("tool_policies", [])}


def workspace_policy_payload() -> dict[str, Any]:
    vault = ensure_vault()
    return {"ok": True, "workspace_policies": vault.get("workspace_policies", [])}


def set_tool_policy(tool_id: str, patch: dict[str, Any]) -> dict[str, Any]:
    vault = ensure_vault()
    policies = vault.get("tool_policies", []) if isinstance(vault.get("tool_policies"), list) else []
    found = False
    for policy in policies:
        if isinstance(policy, dict) and policy.get("id") == tool_id:
            for key in ("enabled", "requires_approval", "risk_level", "workspace_scope", "note"):
                if key in patch:
                    policy[key] = patch[key]
            found = True
            break
    if not found:
        policies.append(
            {
                "id": tool_id,
                "category": str(patch.get("category") or "custom"),
                "risk_level": str(patch.get("risk_level") or "medium"),
                "requires_approval": bool(patch.get("requires_approval", True)),
                "workspace_scope": str(patch.get("workspace_scope") or "current"),
                "enabled": bool(patch.get("enabled", True)),
                "note": str(patch.get("note") or "Manuell ergaenzte Tool Policy."),
            }
        )
    vault["tool_policies"] = policies
    save_vault(vault)
    return {"ok": True, "tool_id": tool_id, "tool_policies": policies}


def environment_hint() -> dict[str, Any]:
    return {
        "ok": True,
        "message": "Secrets werden ueber Umgebungsvariablen oder lokale .env Datei gesetzt, nicht ueber den Vault ausgegeben.",
        "supported_env_vars": [
            "ANTHROPIC_API_KEY",
            "OPENAI_API_KEY",
            "GROQ_API_KEY",
            "GEMINI_API_KEY",
            "OPENROUTER_API_KEY",
            "JARVIS_PROVIDER",
            "JARVIS_MODEL",
        ],
        "configured_env_vars": [
            key
            for key in [
                "ANTHROPIC_API_KEY",
                "OPENAI_API_KEY",
                "GROQ_API_KEY",
                "GEMINI_API_KEY",
                "OPENROUTER_API_KEY",
                "JARVIS_PROVIDER",
                "JARVIS_MODEL",
            ]
            if bool(os.environ.get(key))
        ],
    }
