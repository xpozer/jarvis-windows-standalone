from __future__ import annotations

import json
from typing import Any

import audit_log as audit
from fastapi import HTTPException

from services.actions.common import MAX_READ_BYTES
from services.actions.filesystem import list_dir, read_file

READ_ONLY_TOOLS: dict[str, dict[str, Any]] = {
    "filesystem.list_dir": {
        "id": "filesystem.list_dir",
        "name": "Verzeichnis auflisten",
        "category": "filesystem",
        "description": "Listet Dateien und Ordner innerhalb erlaubter lokaler Pfade.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Absoluter oder relativer Pfad"},
                "limit": {"type": "integer", "minimum": 1, "maximum": 500, "default": 80},
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {"items": {"type": "array"}, "count": {"type": "integer"}},
        },
    },
    "filesystem.read_text": {
        "id": "filesystem.read_text",
        "name": "Textdatei lesen",
        "category": "filesystem",
        "description": "Liest eine Textdatei innerhalb erlaubter lokaler Pfade.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {
            "type": "object",
            "required": ["path"],
            "properties": {
                "path": {"type": "string", "description": "Dateipfad"},
                "max_bytes": {
                    "type": "integer",
                    "minimum": 1024,
                    "maximum": MAX_READ_BYTES,
                    "default": MAX_READ_BYTES,
                },
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {"content": {"type": "string"}, "size": {"type": "integer"}},
        },
    },
    "diagnostics.run_check": {
        "id": "diagnostics.run_check",
        "name": "Diagnose ausfuehren",
        "category": "diagnostics",
        "description": "Fuehrt eine lokale Systemdiagnose aus und liefert pruefbare Check-Ergebnisse.",
        "risk": "low",
        "requires_approval": False,
        "input_schema": {
            "type": "object",
            "properties": {
                "scope": {"type": "string", "enum": ["basic", "deep"], "default": "basic"}
            },
        },
        "output_schema": {
            "type": "object",
            "properties": {"checks": {"type": "array"}, "summary": {"type": "object"}},
        },
    },
}

TOOL_CALL_ENVELOPE: dict[str, Any] = {
    "type": "object",
    "required": ["tool", "args"],
    "properties": {
        "tool": {"type": "string"},
        "args": {"type": "object"},
        "reason": {"type": "string"},
        "risk": {"type": "string", "enum": ["low", "medium", "high", "critical"]},
        "requires_approval": {"type": "boolean"},
    },
}

PROTECTED_PREFIXES = (
    "filesystem.",
    "diagnostics.",
    "knowledge.",
    "audit.",
    "shell.",
    "email.",
    "calendar.",
)


def registry_payload() -> dict[str, Any]:
    return {
        "tool_engine": "o2-read-only",
        "tool_call_envelope": TOOL_CALL_ENVELOPE,
        "tools": list(READ_ONLY_TOOLS.values()),
    }


def knows_tool(tool_id: str) -> bool:
    return tool_id in READ_ONLY_TOOLS


def blocks_unknown_tool(tool_id: str) -> bool:
    return any(tool_id.startswith(prefix) for prefix in PROTECTED_PREFIXES)


def normalize_tool_id(body: dict[str, Any]) -> str:
    return str(
        body.get("tool") or body.get("tool_id") or body.get("id") or body.get("name") or ""
    ).strip()


def run(body: dict[str, Any]) -> dict[str, Any]:
    tool_id = normalize_tool_id(body)
    args = body.get("args") if isinstance(body.get("args"), dict) else {}
    reason = str(body.get("reason") or "").strip()
    if not tool_id:
        raise HTTPException(400, "tool fehlt")
    if tool_id not in READ_ONLY_TOOLS:
        if blocks_unknown_tool(tool_id):
            raise HTTPException(403, f"Tool '{tool_id}' ist im O2 MVP nicht freigegeben.")
        raise HTTPException(404, f"Tool '{tool_id}' nicht gefunden")

    tool = READ_ONLY_TOOLS[tool_id]
    _audit(f"tool_engine_start:{tool_id}", tool_id, tool["risk"], result=reason or "Tool gestartet")
    try:
        result = _execute(tool_id, args)
        error = not bool(result.get("ok", True)) if isinstance(result, dict) else False
        _audit(
            f"tool_engine_{'error' if error else 'success'}:{tool_id}",
            tool_id,
            tool["risk"],
            result=json.dumps(result, ensure_ascii=False)[:240],
            error=str(result.get("error")) if error and isinstance(result, dict) else None,
        )
        return {
            "ok": True,
            "tool_id": tool_id,
            "requires_confirmation": False,
            "requires_approval": False,
            "risk": tool["risk"],
            "result": result,
        }
    except HTTPException:
        _audit(f"tool_engine_error:{tool_id}", tool_id, tool["risk"], error="HTTPException")
        raise
    except Exception as exc:
        _audit(f"tool_engine_error:{tool_id}", tool_id, tool["risk"], error=str(exc))
        raise HTTPException(500, str(exc)) from exc


def _execute(tool_id: str, args: dict[str, Any]) -> dict[str, Any]:
    if tool_id == "filesystem.list_dir":
        return list_dir(args.get("path"), int(args.get("limit") or 80))
    if tool_id == "filesystem.read_text":
        return read_file(str(args.get("path") or ""), int(args.get("max_bytes") or MAX_READ_BYTES))
    if tool_id == "diagnostics.run_check":
        from services import system as system_service

        scope = str(args.get("scope") or "basic").lower()
        if scope == "deep":
            return system_service.api_diagnostic_deep()
        return system_service.api_diagnostic_center()
    raise HTTPException(404, f"Tool '{tool_id}' nicht gefunden")


def _audit(
    action: str, tool_id: str, risk: str, result: str | None = None, error: str | None = None
) -> None:
    try:
        audit.log_action(
            action=action, agent="tools", tool=tool_id, risk_level=risk, result=result, error=error
        )
    except Exception:
        pass
