from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

from services import spotify_client as sp

router = APIRouter(prefix="/spotify", tags=["spotify"])


class ConfigIn(BaseModel):
    client_id: str
    redirect_uri: str = "http://localhost:8000/spotify/auth-callback"


class PlayIn(BaseModel):
    query: str | None = None
    uri: str | None = None


@router.get("/status")
def spotify_status() -> dict:
    return {
        "ok": True,
        "configured": sp.is_configured(),
        "connected": sp.is_connected(),
    }


@router.post("/config")
def spotify_config(body: ConfigIn) -> dict:
    if not body.client_id.strip():
        raise HTTPException(400, "client_id fehlt")
    sp.set_client_id(body.client_id, body.redirect_uri)
    return {"ok": True, "message": "Spotify Client-ID gespeichert"}


@router.get("/auth-url")
def spotify_auth_url() -> dict:
    result = sp.get_auth_url()
    if not result.get("ok"):
        raise HTTPException(400, result.get("error", "Fehler"))
    return result


@router.get("/auth-callback")
def spotify_auth_callback(code: str = Query(...), state: str = Query("")) -> RedirectResponse:
    result = sp.exchange_code(code)
    if result.get("ok"):
        return RedirectResponse("/?spotify=connected")
    return RedirectResponse(f"/?spotify=error&msg={result.get('error', 'unbekannt')}")


@router.get("/current")
def spotify_current() -> dict:
    result = sp.get_current()
    if not result.get("ok"):
        raise HTTPException(400, result.get("error", "Fehler"))
    return result


@router.get("/search")
def spotify_search(q: str = Query(...), limit: int = Query(5, ge=1, le=20)) -> dict:
    if not q.strip():
        raise HTTPException(400, "Suchbegriff fehlt")
    result = sp.search_track(q.strip(), limit=limit)
    if not result.get("ok"):
        raise HTTPException(400, result.get("error", "Fehler"))
    return result


@router.post("/play")
def spotify_play(body: PlayIn) -> dict:
    if body.uri:
        result = sp.play_uri(body.uri)
    elif body.query:
        result = sp.play_by_query(body.query)
    else:
        raise HTTPException(400, "Entweder 'uri' oder 'query' angeben")
    if not result.get("ok"):
        raise HTTPException(400, result.get("error", "Fehler"))
    return result


@router.post("/pause")
def spotify_pause() -> dict:
    result = sp.pause()
    if not result.get("ok"):
        raise HTTPException(400, result.get("error", "Fehler"))
    return result


@router.post("/resume")
def spotify_resume() -> dict:
    result = sp.resume()
    if not result.get("ok"):
        raise HTTPException(400, result.get("error", "Fehler"))
    return result


@router.delete("/disconnect")
def spotify_disconnect() -> dict:
    sp.disconnect()
    return {"ok": True, "message": "Spotify getrennt"}
