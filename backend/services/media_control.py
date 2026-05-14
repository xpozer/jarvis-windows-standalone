from __future__ import annotations

import ctypes
from typing import Any

_VK_MEDIA_PLAY_PAUSE = 0xB3
_VK_MEDIA_NEXT_TRACK = 0xB0
_VK_MEDIA_PREV_TRACK = 0xB1
_VK_VOLUME_UP = 0xAF
_VK_VOLUME_DOWN = 0xAE
_VK_VOLUME_MUTE = 0xAD
_KEYEVENTF_KEYUP = 0x0002


def _press(vk: int) -> None:
    try:
        user32 = ctypes.windll.user32
        user32.keybd_event(vk, 0, 0, 0)
        user32.keybd_event(vk, 0, _KEYEVENTF_KEYUP, 0)
    except AttributeError:
        pass


def play_pause() -> dict[str, Any]:
    _press(_VK_MEDIA_PLAY_PAUSE)
    return {"ok": True, "action": "play_pause"}


def next_track() -> dict[str, Any]:
    _press(_VK_MEDIA_NEXT_TRACK)
    return {"ok": True, "action": "next_track"}


def prev_track() -> dict[str, Any]:
    _press(_VK_MEDIA_PREV_TRACK)
    return {"ok": True, "action": "prev_track"}


def volume_up(steps: int = 2) -> dict[str, Any]:
    n = max(1, min(int(steps), 20))
    for _ in range(n):
        _press(_VK_VOLUME_UP)
    return {"ok": True, "action": "volume_up", "steps": n}


def volume_down(steps: int = 2) -> dict[str, Any]:
    n = max(1, min(int(steps), 20))
    for _ in range(n):
        _press(_VK_VOLUME_DOWN)
    return {"ok": True, "action": "volume_down", "steps": n}


def mute() -> dict[str, Any]:
    _press(_VK_VOLUME_MUTE)
    return {"ok": True, "action": "mute"}


def now_playing() -> dict[str, Any]:
    """Read current media from Spotify window title — no external API needed."""
    try:
        from services import desktop_observe
        windows = desktop_observe.list_windows(limit=100)
    except Exception:
        return {"ok": False, "source": "error", "title": None, "artist": None}

    for win in windows:
        proc = (win.get("process") or "").lower()
        title = win.get("title", "")
        if "spotify" not in proc and "spotify" not in title.lower():
            continue
        # Spotify playing: "Song · Artist · Spotify" or "Song – Artist"
        # Spotify idle: "Spotify Premium" / "Spotify"
        clean = title.strip()
        for sep in ("·", "–", " - "):
            if sep in clean:
                parts = [p.strip() for p in clean.split(sep)]
                parts = [p for p in parts if p and p.lower() not in ("spotify", "spotify premium")]
                if len(parts) >= 2:
                    return {"ok": True, "title": parts[0], "artist": parts[1], "window_title": title, "source": "window_title"}
                if len(parts) == 1:
                    return {"ok": True, "title": parts[0], "artist": "", "window_title": title, "source": "window_title"}
                break
        return {"ok": True, "title": clean, "artist": "", "window_title": title, "source": "window_title"}

    return {"ok": True, "title": None, "artist": None, "source": "not_found", "message": "Kein laufendes Medium gefunden"}
