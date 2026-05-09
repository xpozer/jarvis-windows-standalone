from __future__ import annotations

from fastapi import APIRouter, Request

from services import tray

router = APIRouter(prefix="/tray", tags=["tray"])


async def read_json(req: Request) -> dict:
    try:
        body = await req.json()
    except Exception:
        return {}
    return body if isinstance(body, dict) else {}


@router.get("/status")
def tray_status() -> dict:
    return tray.status()


@router.post("/pause")
async def tray_pause(req: Request) -> dict:
    body = await read_json(req)
    return tray.pause(int(body.get("minutes") or 60))


@router.post("/mic-off")
def tray_mic_off() -> dict:
    return tray.mic_off()


@router.post("/resume")
def tray_resume() -> dict:
    return tray.resume()


@router.post("/open")
async def tray_open(req: Request) -> dict:
    body = await read_json(req)
    return tray.open_jarvis(str(body.get("url") or ""))
