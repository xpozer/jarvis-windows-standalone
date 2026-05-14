"""B10.3 — MCP Client: connects to MCP servers via HTTP JSON-RPC 2.0."""
from __future__ import annotations

import json
import time
import uuid
from typing import Any
from urllib import error, request as url_request

from utils import log

DEFAULT_TIMEOUT = 10


def _rpc(url: str, method: str, params: dict | None = None, timeout: int = DEFAULT_TIMEOUT) -> Any:
    payload = {
        "jsonrpc": "2.0",
        "id": str(uuid.uuid4()),
        "method": method,
        "params": params or {},
    }
    data = json.dumps(payload).encode("utf-8")
    req = url_request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with url_request.urlopen(req, timeout=timeout) as resp:
            body = json.loads(resp.read().decode("utf-8"))
            if "error" in body:
                raise RuntimeError(f"MCP RPC error: {body['error']}")
            return body.get("result")
    except error.URLError as exc:
        raise ConnectionError(f"MCP server nicht erreichbar: {exc.reason}") from exc


def initialize(url: str) -> dict:
    return _rpc(url, "initialize", {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {"name": "JARVIS", "version": "1.0"},
    }) or {}


def list_tools(url: str) -> list[dict]:
    result = _rpc(url, "tools/list")
    if isinstance(result, dict):
        return result.get("tools", [])
    return []


def call_tool(url: str, tool_name: str, arguments: dict) -> dict:
    result = _rpc(url, "tools/call", {"name": tool_name, "arguments": arguments})
    if isinstance(result, dict):
        return result
    return {"content": [{"type": "text", "text": str(result)}]}


def ping(url: str) -> bool:
    try:
        _rpc(url, "ping", timeout=3)
        return True
    except Exception:
        try:
            list_tools(url)
            return True
        except Exception:
            return False
