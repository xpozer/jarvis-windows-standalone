"""B12 M9 — MCP stdio transport: spawn a local MCP server process and communicate via JSON-RPC."""
from __future__ import annotations

import json
import subprocess
import threading
import uuid
from typing import Any

from utils import log

_PROCESS_REGISTRY: dict[str, "_StdioProcess"] = {}
_LOCK = threading.Lock()


class _StdioProcess:
    def __init__(self, server_id: str, command: str, args: list[str], env: dict | None = None):
        self.server_id = server_id
        self._pending: dict[str, Any] = {}
        self._pending_lock = threading.Lock()
        full_cmd = [command, *args]
        self._proc = subprocess.Popen(
            full_cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            env=env,
        )
        self._reader = threading.Thread(target=self._read_loop, daemon=True)
        self._reader.start()

    def _read_loop(self):
        assert self._proc.stdout
        for line in self._proc.stdout:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
                msg_id = msg.get("id")
                if msg_id and msg_id in self._pending:
                    with self._pending_lock:
                        event = self._pending.pop(msg_id, None)
                    if event is not None:
                        event["result"] = msg
                        event["done"].set()
            except json.JSONDecodeError:
                pass

    def rpc(self, method: str, params: dict | None = None, timeout: int = 15) -> Any:
        if self._proc.poll() is not None:
            raise RuntimeError("MCP stdio process has exited")
        msg_id = str(uuid.uuid4())
        payload = json.dumps({"jsonrpc": "2.0", "id": msg_id, "method": method, "params": params or {}}) + "\n"
        done_event = threading.Event()
        slot: dict[str, Any] = {"done": done_event, "result": None}
        with self._pending_lock:
            self._pending[msg_id] = slot
        assert self._proc.stdin
        self._proc.stdin.write(payload)
        self._proc.stdin.flush()
        if not done_event.wait(timeout):
            with self._pending_lock:
                self._pending.pop(msg_id, None)
            raise TimeoutError(f"MCP stdio RPC timeout: {method}")
        response = slot["result"]
        if response and "error" in response:
            raise RuntimeError(f"MCP RPC error: {response['error']}")
        return (response or {}).get("result")

    def terminate(self):
        try:
            self._proc.terminate()
        except Exception:
            pass


def _get_or_spawn(server_id: str, command: str, args: list[str]) -> "_StdioProcess":
    with _LOCK:
        proc = _PROCESS_REGISTRY.get(server_id)
        if proc and proc._proc.poll() is None:
            return proc
        proc = _StdioProcess(server_id, command, args)
        _PROCESS_REGISTRY[server_id] = proc
        return proc


def initialize(server_id: str, command: str, args: list[str]) -> dict:
    proc = _get_or_spawn(server_id, command, args)
    return proc.rpc("initialize", {
        "protocolVersion": "2024-11-05",
        "capabilities": {},
        "clientInfo": {"name": "JARVIS", "version": "1.0"},
    }) or {}


def list_tools(server_id: str, command: str, args: list[str]) -> list[dict]:
    proc = _get_or_spawn(server_id, command, args)
    result = proc.rpc("tools/list")
    if isinstance(result, dict):
        return result.get("tools", [])
    return []


def call_tool(server_id: str, command: str, args: list[str], tool_name: str, arguments: dict) -> dict:
    proc = _get_or_spawn(server_id, command, args)
    result = proc.rpc("tools/call", {"name": tool_name, "arguments": arguments})
    if isinstance(result, dict):
        return result
    return {"content": [{"type": "text", "text": str(result)}]}


def ping(server_id: str, command: str, args: list[str]) -> bool:
    try:
        proc = _get_or_spawn(server_id, command, args)
        return proc._proc.poll() is None
    except Exception:
        return False


def shutdown_all():
    with _LOCK:
        for proc in _PROCESS_REGISTRY.values():
            proc.terminate()
        _PROCESS_REGISTRY.clear()
