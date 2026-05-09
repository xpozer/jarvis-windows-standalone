"""WebSocket endpoints for the JARVIS HUD telemetry."""
from __future__ import annotations

import asyncio
import time
from typing import Any

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from services import realtime_bus
from routes.metrics import system_metrics


router = APIRouter()


@router.websocket("/ws/telemetry")
async def ws_telemetry(websocket: WebSocket) -> None:
    await websocket.accept()
    queue = realtime_bus.subscribe("telemetry")
    try:
        # send one frame immediately so the client doesn't wait 500ms
        await websocket.send_json(_telemetry_frame())
        while True:
            try:
                payload = await asyncio.wait_for(queue.get(), timeout=1.0)
            except asyncio.TimeoutError:
                # let the client send pings; loop back so disconnects are detected
                continue
            await websocket.send_json(payload)
    except WebSocketDisconnect:
        pass
    finally:
        realtime_bus.unsubscribe("telemetry", queue)


@router.websocket("/ws/audit")
async def ws_audit(websocket: WebSocket) -> None:
    await websocket.accept()
    queue = realtime_bus.subscribe("audit")
    try:
        # prefill with the most recent entries so the HUD has something to show
        try:
            from services import audit as audit_service
            initial = audit_service.api_audit_log(limit=5, agent="", risk_level="", has_error="")
            await websocket.send_json({"type": "snapshot", "entries": initial.get("entries", initial.get("log", []))})
        except Exception:
            await websocket.send_json({"type": "snapshot", "entries": []})

        while True:
            try:
                entry = await asyncio.wait_for(queue.get(), timeout=1.0)
            except asyncio.TimeoutError:
                continue
            await websocket.send_json({"type": "entry", "entry": entry})
    except WebSocketDisconnect:
        pass
    finally:
        realtime_bus.unsubscribe("audit", queue)


@router.websocket("/ws/orb-state")
async def ws_orb_state(websocket: WebSocket) -> None:
    await websocket.accept()
    queue = realtime_bus.subscribe("orb-state")
    try:
        # send a baseline so the client immediately knows the channel works
        await websocket.send_json({"state": "idle", "duration_ms": 0, "reason": "init"})
        while True:
            try:
                pulse = await asyncio.wait_for(queue.get(), timeout=1.0)
            except asyncio.TimeoutError:
                continue
            await websocket.send_json(pulse)
    except WebSocketDisconnect:
        pass
    finally:
        realtime_bus.unsubscribe("orb-state", queue)


@router.websocket("/ws/wake")
async def ws_wake(websocket: WebSocket) -> None:
    """Wake-word events: started, stopped, trigger, transcript."""
    await websocket.accept()
    queue = realtime_bus.subscribe("wake")
    try:
        # Send current status snapshot
        try:
            from services import wake_word
            await websocket.send_json({"type": "status", **wake_word.status_dict()})
        except Exception:
            await websocket.send_json({"type": "status", "available": False})
        while True:
            try:
                event = await asyncio.wait_for(queue.get(), timeout=1.0)
            except asyncio.TimeoutError:
                continue
            await websocket.send_json(event)
    except WebSocketDisconnect:
        pass
    finally:
        realtime_bus.unsubscribe("wake", queue)


def _telemetry_frame() -> dict:
    try:
        m = system_metrics()
    except Exception:
        m = {}
    return {
        "ts": time.time(),
        "metrics": m,
    }


async def telemetry_loop() -> None:
    """Background task: broadcast a telemetry frame every 500ms."""
    while True:
        try:
            await realtime_bus.publish("telemetry", _telemetry_frame())
        except Exception:
            pass
        await asyncio.sleep(0.5)
