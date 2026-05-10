from __future__ import annotations

import json
import uuid
from typing import Any

from fastapi import HTTPException

from services import plan_engine
from services.runtime.db import connect, init_runtime, now_iso, row_to_dict


VALID_RISKS = {"low", "medium", "high", "critical"}


def create_template(body: dict[str, Any]) -> dict[str, Any]:
    init_runtime()
    name = str(body.get("name") or "").strip()
    if not name:
        raise ValueError("Template-Name fehlt.")
    steps = _steps(body.get("steps"))
    risk = _risk(body.get("risk"), steps)
    ts = now_iso()
    item = {
        "id": str(body.get("id") or f"tmpl_{uuid.uuid4().hex}"),
        "name": name[:160],
        "description": str(body.get("description") or "")[:600],
        "steps_json": json.dumps(steps, ensure_ascii=False),
        "risk": risk,
        "enabled": 1 if body.get("enabled", True) else 0,
        "version": 1,
        "workspace_id": str(body.get("workspace_id") or "default").strip() or "default",
        "created_at": ts,
        "updated_at": ts,
    }
    with connect() as db:
        db.execute(
            """
            INSERT INTO operator_templates(id, name, description, steps_json, risk, enabled, version, workspace_id, created_at, updated_at)
            VALUES (:id, :name, :description, :steps_json, :risk, :enabled, :version, :workspace_id, :created_at, :updated_at)
            """,
            item,
        )
    return {"ok": True, "template": get_template(item["id"])}


def list_templates(workspace_id: str | None = None, include_disabled: bool = True, limit: int = 50) -> dict[str, Any]:
    init_runtime()
    ws = (workspace_id or "").strip()
    max_items = max(1, min(int(limit or 50), 120))
    filters: list[str] = []
    params: list[Any] = []
    if ws:
        filters.append("workspace_id = ?")
        params.append(ws)
    if not include_disabled:
        filters.append("enabled = 1")
    sql = "SELECT * FROM operator_templates"
    if filters:
        sql += " WHERE " + " AND ".join(filters)
    sql += " ORDER BY updated_at DESC LIMIT ?"
    params.append(max_items)
    with connect() as db:
        rows = db.execute(sql, params).fetchall()
    templates = [_template_out(row_to_dict(row)) for row in rows]
    return {"ok": True, "count": len(templates), "templates": templates}


def get_template(template_id: str) -> dict[str, Any] | None:
    init_runtime()
    with connect() as db:
        row = db.execute("SELECT * FROM operator_templates WHERE id = ?", (template_id,)).fetchone()
    return _template_out(row_to_dict(row)) if row else None


def patch_template(template_id: str, body: dict[str, Any]) -> dict[str, Any]:
    init_runtime()
    current = get_template(template_id)
    if not current:
        raise KeyError("Template nicht gefunden.")
    steps = _steps(body.get("steps")) if "steps" in body else current["steps"]
    risk = _risk(body.get("risk"), steps) if "risk" in body or "steps" in body else current["risk"]
    next_item = {
        "id": template_id,
        "name": str(body.get("name") or current["name"]).strip()[:160],
        "description": str(body.get("description") if "description" in body else current.get("description") or "")[:600],
        "steps_json": json.dumps(steps, ensure_ascii=False),
        "risk": risk,
        "enabled": 1 if bool(body.get("enabled", current.get("enabled", True))) else 0,
        "version": int(current.get("version") or 1) + 1,
        "workspace_id": str(body.get("workspace_id") or current.get("workspace_id") or "default"),
        "updated_at": now_iso(),
    }
    with connect() as db:
        db.execute(
            """
            UPDATE operator_templates
               SET name = :name, description = :description, steps_json = :steps_json,
                   risk = :risk, enabled = :enabled, version = :version,
                   workspace_id = :workspace_id, updated_at = :updated_at
             WHERE id = :id
            """,
            next_item,
        )
    return {"ok": True, "template": get_template(template_id)}


def run_template(template_id: str) -> dict[str, Any]:
    template = get_template(template_id)
    if not template:
        raise KeyError("Template nicht gefunden.")
    if not template.get("enabled"):
        raise RuntimeError("Template ist deaktiviert.")
    run_id = f"tmpl_{template_id}_v{template['version']}_{uuid.uuid4().hex[:8]}"
    try:
        plan = plan_engine.run_plan(
            {
                "plan_id": run_id,
                "goal": template["name"],
                "workspace_id": template.get("workspace_id") or "default",
                "steps": template.get("steps") or [],
            }
        )
    except HTTPException as exc:
        raise ValueError(str(exc.detail)) from exc
    return {
        "ok": bool(plan.get("ok")),
        "run_id": run_id,
        "template": template,
        "plan": plan,
        "risk": template.get("risk"),
    }


def _template_out(item: dict[str, Any]) -> dict[str, Any]:
    steps = item.get("steps")
    if steps is None:
        try:
            steps = json.loads(str(item.get("steps_json") or "[]"))
        except Exception:
            steps = []
    return {
        "id": item.get("id"),
        "name": item.get("name"),
        "description": item.get("description") or "",
        "steps": steps if isinstance(steps, list) else [],
        "risk": item.get("risk") or "low",
        "enabled": bool(item.get("enabled")),
        "version": int(item.get("version") or 1),
        "workspace_id": item.get("workspace_id") or "default",
        "created_at": item.get("created_at"),
        "updated_at": item.get("updated_at"),
    }


def _steps(raw: Any) -> list[dict[str, Any]]:
    return plan_engine.normalize_steps(raw)


def _risk(value: Any, steps: list[dict[str, Any]]) -> str:
    explicit = str(value or "").strip().lower()
    if explicit in VALID_RISKS:
        return explicit
    text = json.dumps(steps, ensure_ascii=False).lower()
    if any(token in text for token in ["delete", "send", "password", "token", "secret"]):
        return "critical"
    if any(token in text for token in ["write", "email", "desktop", "shell"]):
        return "high"
    return "low"
