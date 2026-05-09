from __future__ import annotations

import json
import socket
import webbrowser
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from config import DATA_DIR

TRAY_STATE_FILE = DATA_DIR / "tray_state.json"
DEFAULT_URL = "http://127.0.0.1:8000"
CONTROLS = ["open", "mic_off", "pause_1h", "status", "exit"]


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def default_state() -> dict[str, Any]:
    return {
        "mode": "idle",
        "mic": "off",
        "paused_until": None,
        "pause_minutes": 0,
        "url": DEFAULT_URL,
        "updated_at": now_iso(),
    }


def read_state() -> dict[str, Any]:
    if not TRAY_STATE_FILE.exists():
        return default_state()
    try:
        data = json.loads(TRAY_STATE_FILE.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return default_state()
    except Exception:
        return default_state()
    return {**default_state(), **data}


def write_state(state: dict[str, Any]) -> dict[str, Any]:
    TRAY_STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    clean = {**default_state(), **state, "updated_at": now_iso()}
    tmp = TRAY_STATE_FILE.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(clean, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(TRAY_STATE_FILE)
    return clean


def backend_online(host: str = "127.0.0.1", port: int = 8000, timeout: float = 0.25) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def status() -> dict[str, Any]:
    state = read_state()
    return {
        "ok": True,
        "tray": state,
        "backend": {
            "url": state.get("url") or DEFAULT_URL,
            "online": backend_online(),
        },
        "controls": CONTROLS,
        "privacy": {
            "always_on_audio": False,
            "raw_audio_saved": False,
            "default": "mic_off",
        },
    }


def pause(minutes: int = 60) -> dict[str, Any]:
    safe_minutes = max(1, min(int(minutes or 60), 24 * 60))
    until = datetime.now(timezone.utc) + timedelta(minutes=safe_minutes)
    state = write_state(
        {
            **read_state(),
            "mode": "paused",
            "mic": "off",
            "pause_minutes": safe_minutes,
            "paused_until": until.isoformat(),
        }
    )
    return {"ok": True, "tray": state}


def mic_off() -> dict[str, Any]:
    state = write_state({**read_state(), "mic": "off"})
    return {"ok": True, "tray": state}


def resume() -> dict[str, Any]:
    state = write_state({**read_state(), "mode": "idle", "paused_until": None, "pause_minutes": 0})
    return {"ok": True, "tray": state}


def open_jarvis(url: str | None = None) -> dict[str, Any]:
    target = (url or read_state().get("url") or DEFAULT_URL).strip()
    opened = webbrowser.open(target, new=2, autoraise=True)
    state = write_state({**read_state(), "url": target})
    return {"ok": bool(opened), "url": target, "tray": state}


def state_file(path: str | Path) -> None:
    global TRAY_STATE_FILE
    TRAY_STATE_FILE = Path(path)
