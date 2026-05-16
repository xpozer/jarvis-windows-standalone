"""B10.3 — MCP Server Registry: load, save, discover servers and map RiskLevels."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from services.mcp_client import initialize, list_tools, ping
from utils import log, read_json, write_json

BASE_DIR = Path(__file__).resolve().parent.parent.parent
MCP_CONFIG_FILE = BASE_DIR / ".mcp.json"
MCP_REGISTRY_FILE = Path(__file__).resolve().parent.parent / "data" / "mcp_servers.json"

# MCP tool annotations → JARVIS RiskLevel mapping
ANNOTATION_RISK_MAP = {
    "destructive": "high",
    "readOnly": "low",
    "read-only": "low",
    "write": "medium",
    "execute": "high",
    "network": "medium",
}

DEFAULT_RISK = "medium"


def _infer_risk(tool: dict) -> str:
    annotations = tool.get("annotations") or {}
    if isinstance(annotations, dict):
        if annotations.get("destructiveHint") or annotations.get("destructive"):
            return "high"
        if annotations.get("readOnlyHint") or annotations.get("readOnly"):
            return "low"
    name = tool.get("name", "").lower()
    if any(k in name for k in ("delete", "remove", "destroy", "write", "exec", "run", "shell")):
        return "high"
    if any(k in name for k in ("read", "get", "list", "search", "fetch")):
        return "low"
    return DEFAULT_RISK


def load_registry() -> list[dict]:
    data = read_json(MCP_REGISTRY_FILE, [])
    return data if isinstance(data, list) else []


def save_registry(servers: list[dict]) -> None:
    write_json(MCP_REGISTRY_FILE, servers)


def discover_from_mcp_json() -> list[dict]:
    """Load servers from .mcp.json at project root (standard MCP config format)."""
    if not MCP_CONFIG_FILE.exists():
        return []
    try:
        with open(MCP_CONFIG_FILE, encoding="utf-8") as f:
            config = json.load(f)
        discovered = []
        for name, spec in (config.get("mcpServers") or {}).items():
            url = spec.get("url")
            command = spec.get("command")
            args = spec.get("args") or []
            if not url and not command:
                continue
            entry: dict = {
                "id": name,
                "name": name,
                "source": ".mcp.json",
                "enabled": True,
                "tools": [],
                "status": "unknown",
            }
            if url:
                entry["url"] = url
                entry["transport"] = "http"
            else:
                entry["command"] = command
                entry["args"] = args
                entry["transport"] = "stdio"
                entry["url"] = ""
            discovered.append(entry)
        return discovered
    except Exception as exc:
        log("WARN", "mcp.json parse fehler", error=str(exc))
        return []


def add_server(name: str, url: str = "", command: str = "", args: list[str] | None = None, transport: str = "http") -> dict:
    servers = load_registry()
    existing = next((s for s in servers if s["id"] == name), None)
    if existing:
        return existing
    entry: dict = {
        "id": name,
        "name": name,
        "url": url,
        "source": "manual",
        "enabled": True,
        "trust_level": "sandboxed",
        "tool_overrides": {},
        "tools": [],
        "status": "unknown",
        "transport": transport,
    }
    if transport == "stdio":
        entry["command"] = command
        entry["args"] = args or []
    servers.append(entry)
    save_registry(servers)
    return entry


def remove_server(server_id: str) -> bool:
    servers = load_registry()
    new = [s for s in servers if s["id"] != server_id]
    if len(new) == len(servers):
        return False
    save_registry(new)
    return True


def refresh_server(server_id: str) -> dict:
    servers = load_registry()
    server = next((s for s in servers if s["id"] == server_id), None)
    if not server:
        raise ValueError(f"Server '{server_id}' nicht gefunden.")

    try:
        transport = server.get("transport", "http")
        if transport == "stdio":
            from services import mcp_stdio_client
            cmd = server.get("command", "")
            args = server.get("args") or []
            mcp_stdio_client.initialize(server_id, cmd, args)
            raw_tools = mcp_stdio_client.list_tools(server_id, cmd, args)
        else:
            initialize(server["url"])
            raw_tools = list_tools(server["url"])
        mapped_tools = []
        for t in raw_tools:
            mapped_tools.append({
                "name": t.get("name", ""),
                "description": t.get("description", ""),
                "risk_level": _infer_risk(t),
                "requires_confirmation": _infer_risk(t) in ("medium", "high"),
                "input_schema": t.get("inputSchema") or {},
                "annotations": t.get("annotations") or {},
            })
        server["tools"] = mapped_tools
        server["status"] = "online"
        server["tool_count"] = len(mapped_tools)
    except Exception as exc:
        server["status"] = "offline"
        server["error"] = str(exc)
        log("WARN", f"MCP server refresh fehler: {server_id}", error=str(exc))

    save_registry(servers)
    return server


def get_all_mcp_tools() -> list[dict]:
    """Return all tools from all enabled online servers, with server prefix."""
    servers = load_registry()
    tools = []
    for server in servers:
        if not server.get("enabled") or server.get("status") != "online":
            continue
        for tool in server.get("tools", []):
            tools.append({
                **tool,
                "id": f"mcp__{server['id']}__{tool['name']}",
                "category": "mcp",
                "server_id": server["id"],
                "server_url": server["url"],
            })
    return tools


def sync_from_mcp_json() -> dict:
    """Discover servers from .mcp.json and add new ones to registry."""
    discovered = discover_from_mcp_json()
    existing = load_registry()
    existing_ids = {s["id"] for s in existing}
    added = []
    for s in discovered:
        if s["id"] not in existing_ids:
            existing.append(s)
            added.append(s["id"])
    save_registry(existing)
    return {"added": added, "total": len(existing)}


TRUST_LEVELS = ("trusted", "sandboxed", "blocked")


def set_server_trust(
    server_id: str,
    trust_level: str,
    tool_overrides: dict[str, str] | None = None,
) -> dict:
    if trust_level not in TRUST_LEVELS:
        raise ValueError(f"trust_level must be one of {TRUST_LEVELS}")
    servers = load_registry()
    server = next((s for s in servers if s["id"] == server_id), None)
    if not server:
        raise ValueError(f"Server '{server_id}' not found")
    server["trust_level"] = trust_level
    if tool_overrides is not None:
        server["tool_overrides"] = {
            k: v for k, v in tool_overrides.items() if v in ("allow", "deny")
        }
    save_registry(servers)
    return server


def get_tool_permission(server: dict, tool_name: str) -> str:
    """Return 'allow', 'deny', or 'confirm' for a tool on a server."""
    trust = server.get("trust_level") or "sandboxed"
    if trust == "blocked":
        return "deny"
    overrides = server.get("tool_overrides") or {}
    if tool_name in overrides:
        return overrides[tool_name]
    if trust == "trusted":
        return "allow"
    tool = next((t for t in server.get("tools", []) if t.get("name") == tool_name), None)
    risk = (tool or {}).get("risk_level") or "medium"
    if risk == "low":
        return "allow"
    return "confirm"
