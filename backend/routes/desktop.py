from __future__ import annotations

from fastapi import APIRouter, Query

from services import desktop_observe

router = APIRouter(prefix="/desktop", tags=["desktop-observe"])


@router.get("/windows")
def get_windows(limit: int = Query(50, ge=1, le=200)):
    """Listet sichtbare Fenster mit Titel, PID und Prozessname."""
    windows = desktop_observe.list_windows(limit=limit)
    return {"ok": True, "windows": windows, "count": len(windows)}


@router.get("/active-window")
def get_active_window():
    """Gibt das aktuell im Vordergrund aktive Fenster zurück."""
    window = desktop_observe.active_window()
    return {"ok": True, "window": window if window else None}


@router.get("/screenshot-meta")
def get_screenshot_meta():
    """Liefert Bildschirmgröße und Zeitstempel. Kein Screenshot-Inhalt."""
    meta = desktop_observe.screenshot_meta()
    return {"ok": True, "meta": meta}


@router.get("/status")
def get_status():
    """Desktop Observe Status-Endpoint."""
    return {
        "ok": True,
        "observe": True,
        "control": True,
        "control_requires_approval": True,
        "allowed_control": ["desktop.click", "desktop.type_text"],
        "note": "Desktop Observe ist aktiv. Desktop Control ist nur nach sichtbarer Freigabe erlaubt.",
    }
