"""B10.3 — MCP server management API."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from services.mcp_client import call_tool, ping
from services.mcp_registry import (
    add_server,
    get_all_mcp_tools,
    get_tool_permission,
    load_registry,
    refresh_server,
    remove_server,
    set_server_trust,
    sync_from_mcp_json,
)

router = APIRouter(prefix="/api/mcp", tags=["mcp"])


class AddServerRequest(BaseModel):
    name: str
    url: str


class CallToolRequest(BaseModel):
    server_id: str
    tool_name: str
    arguments: dict = {}


@router.get("/servers")
def list_servers():
    return {"servers": load_registry()}


@router.post("/servers")
def add_mcp_server(req: AddServerRequest):
    server = add_server(req.name, req.url)
    return {"server": server}


@router.delete("/servers/{server_id}")
def delete_server(server_id: str):
    ok = remove_server(server_id)
    if not ok:
        raise HTTPException(status_code=404, detail=f"Server '{server_id}' nicht gefunden.")
    return {"removed": server_id}


@router.post("/servers/{server_id}/refresh")
def refresh_mcp_server(server_id: str):
    try:
        server = refresh_server(server_id)
        return {"server": server}
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.get("/servers/{server_id}/ping")
def ping_server(server_id: str):
    servers = load_registry()
    server = next((s for s in servers if s["id"] == server_id), None)
    if not server:
        raise HTTPException(status_code=404, detail="Server nicht gefunden.")
    transport = server.get("transport", "http")
    if transport == "stdio":
        from services import mcp_stdio_client
        ok = mcp_stdio_client.ping(server["id"], server.get("command", ""), server.get("args") or [])
    else:
        ok = ping(server["url"])
    reachable = ok
    return {"server_id": server_id, "reachable": reachable}


@router.get("/tools")
def list_mcp_tools():
    return {"tools": get_all_mcp_tools()}


@router.post("/tools/call")
def execute_mcp_tool(req: CallToolRequest):
    servers = load_registry()
    server = next((s for s in servers if s["id"] == req.server_id), None)
    if not server:
        raise HTTPException(status_code=404, detail=f"Server '{req.server_id}' nicht gefunden.")
    if not server.get("enabled"):
        raise HTTPException(status_code=403, detail="Server ist deaktiviert.")
    permission = get_tool_permission(server, req.tool_name)
    if permission == "deny":
        raise HTTPException(
            status_code=403,
            detail=f"Tool '{req.tool_name}' is blocked by trust policy (server trust_level='{server.get('trust_level', 'sandboxed')}').",
        )
    if permission == "confirm":
        raise HTTPException(
            status_code=202,
            detail={
                "requires_confirmation": True,
                "server_id": req.server_id,
                "tool": req.tool_name,
                "trust_level": server.get("trust_level", "sandboxed"),
                "hint": "Set server trust_level to 'trusted' or add a tool override via PATCH /api/mcp/servers/{id}/trust to allow execution.",
            },
        )
    try:
        transport = server.get("transport", "http")
        if transport == "stdio":
            from services import mcp_stdio_client
            result = mcp_stdio_client.call_tool(
                req.server_id, server.get("command", ""), server.get("args") or [], req.tool_name, req.arguments
            )
        else:
            result = call_tool(server["url"], req.tool_name, req.arguments)
        return {"result": result, "server_id": req.server_id, "tool": req.tool_name}
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@router.post("/sync")
def sync_mcp_json():
    return sync_from_mcp_json()


class TrustRequest(BaseModel):
    trust_level: str
    tool_overrides: dict = {}


@router.patch("/servers/{server_id}/trust")
def set_trust(server_id: str, req: TrustRequest):
    """Set trust level and optional per-tool overrides for an MCP server."""
    try:
        server = set_server_trust(
            server_id,
            req.trust_level,
            tool_overrides=req.tool_overrides or None,
        )
        return {"ok": True, "server": server}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/servers/{server_id}/trust")
def get_trust(server_id: str):
    """Get the current trust configuration for an MCP server."""
    servers = load_registry()
    server = next((s for s in servers if s["id"] == server_id), None)
    if not server:
        raise HTTPException(status_code=404, detail="Server nicht gefunden.")
    return {
        "ok": True,
        "server_id": server_id,
        "trust_level": server.get("trust_level") or "sandboxed",
        "tool_overrides": server.get("tool_overrides") or {},
        "tools_summary": [
            {
                "name": t["name"],
                "risk_level": t.get("risk_level"),
                "permission": get_tool_permission(server, t["name"]),
            }
            for t in server.get("tools", [])
        ],
    }
