"""B10.3 — MCP server management API."""
from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from services.mcp_client import call_tool, ping
from services.mcp_registry import (
    add_server,
    get_all_mcp_tools,
    load_registry,
    refresh_server,
    remove_server,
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
    reachable = ping(server["url"])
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
    try:
        result = call_tool(server["url"], req.tool_name, req.arguments)
        return {"result": result, "server_id": req.server_id, "tool": req.tool_name}
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc))


@router.post("/sync")
def sync_mcp_json():
    return sync_from_mcp_json()
