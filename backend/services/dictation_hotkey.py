from __future__ import annotations

import ctypes
import ctypes.wintypes
import threading
import time
from datetime import datetime, timezone
from typing import Any

import audit_log as audit
from config import DATA_DIR
from utils import log, read_json, write_json

HOTKEY_STATE_FILE = DATA_DIR / "dictation_hotkey_state.json"

# Win32
_MOD_CTRL = 0x0002
_MOD_ALT = 0x0001
_MOD_SHIFT = 0x0004
_MOD_WIN = 0x0008
_WM_HOTKEY = 0x0312
_PM_REMOVE = 0x0001
_HOTKEY_ID = 7743

_MOD_MAP = {"ctrl": _MOD_CTRL, "alt": _MOD_ALT, "shift": _MOD_SHIFT, "win": _MOD_WIN}
_VK_MAP: dict[str, int] = {
    "space": 0x20, "enter": 0x0D, "tab": 0x09, "escape": 0x1B, "esc": 0x1B,
    "f1": 0x70, "f2": 0x71, "f3": 0x72, "f4": 0x73, "f5": 0x74,
    "f6": 0x75, "f7": 0x76, "f8": 0x77, "f9": 0x78, "f10": 0x79,
    "f11": 0x7A, "f12": 0x7B,
}
for _i, _ch in enumerate("abcdefghijklmnopqrstuvwxyz"):
    _VK_MAP[_ch] = 0x41 + _i

DEFAULT_STATE: dict[str, Any] = {
    "enabled": False,
    "registered": False,
    "runner_active": False,
    "combo": "Ctrl+Alt+Space",
    "mode": "idle",
    "last_event": None,
    "last_error": None,
    "updated_at": None,
    "safety": {
        "direct_insert_enabled": False,
        "approval_required_for_insert": True,
        "clipboard_review_only": True,
    },
}

_runner_thread: threading.Thread | None = None
_stop_event = threading.Event()


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_state() -> dict[str, Any]:
    data = read_json(HOTKEY_STATE_FILE, {})
    state = dict(DEFAULT_STATE)
    state["safety"] = dict(DEFAULT_STATE["safety"])
    if isinstance(data, dict):
        state.update(data)
        if isinstance(data.get("safety"), dict):
            state["safety"].update(data["safety"])
    state["updated_at"] = state.get("updated_at") or now_iso()
    return state


def save_state(state: dict[str, Any]) -> dict[str, Any]:
    state["updated_at"] = now_iso()
    state["registered"] = bool(state.get("registered"))
    state["runner_active"] = bool(state.get("runner_active"))
    state["enabled"] = bool(state.get("enabled"))
    state["safety"] = {
        "direct_insert_enabled": False,
        "approval_required_for_insert": True,
        "clipboard_review_only": True,
    }
    write_json(HOTKEY_STATE_FILE, state)
    return state


def _update_state(**kwargs: Any) -> None:
    state = load_state()
    state.update(kwargs)
    save_state(state)


def _parse_combo(combo: str) -> tuple[int, int] | None:
    parts = [p.strip().lower() for p in combo.split("+")]
    mods = 0
    vk: int | None = None
    for p in parts:
        if p in _MOD_MAP:
            mods |= _MOD_MAP[p]
        elif p in _VK_MAP:
            vk = _VK_MAP[p]
        elif len(p) == 1 and p.isalpha():
            vk = ord(p.upper())
        elif len(p) == 1 and p.isdigit():
            vk = ord(p)
    return (mods, vk) if vk is not None else None


def _on_hotkey_pressed(combo: str) -> None:
    log("INFO", "dictation_hotkey.fired", combo=combo)
    signal_pressed(source="os_hotkey")
    try:
        from services import dictation as _dict
        _dict.start_session(source="hotkey_os")
    except Exception as exc:
        log("WARN", "dictation_hotkey.start_session_failed", error=str(exc))
    try:
        from services import realtime_bus as _bus
        _bus.emit("dictation_hotkey_pressed", {"combo": combo, "source": "os_hotkey"})
    except Exception:
        pass


def _hotkey_message_loop(combo: str) -> None:
    parsed = _parse_combo(combo)
    if parsed is None:
        log("WARN", "dictation_hotkey.parse_failed", combo=combo)
        _update_state(registered=False, last_error=f"Cannot parse combo: {combo}")
        return

    mods, vk = parsed
    user32 = ctypes.windll.user32

    if not user32.RegisterHotKey(None, _HOTKEY_ID, mods, vk):
        err = ctypes.get_last_error()
        log("WARN", "dictation_hotkey.register_failed", combo=combo, win32_error=err)
        _update_state(registered=False, last_error=f"RegisterHotKey failed (win32={err})")
        return

    _update_state(registered=True, mode="os_registered", last_error=None)
    log("INFO", "dictation_hotkey.registered", combo=combo)

    msg = ctypes.wintypes.MSG()
    while not _stop_event.is_set():
        if user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, _PM_REMOVE):
            if msg.message == _WM_HOTKEY and msg.wParam == _HOTKEY_ID:
                _on_hotkey_pressed(combo)
        else:
            time.sleep(0.05)

    user32.UnregisterHotKey(None, _HOTKEY_ID)
    _update_state(registered=False, mode="idle")
    log("INFO", "dictation_hotkey.unregistered", combo=combo)


def configure(combo: str | None = None, enabled: bool | None = None) -> dict[str, Any]:
    state = load_state()
    if combo is not None:
        value = str(combo or "").strip()
        if value:
            state["combo"] = value
    if enabled is not None:
        state["enabled"] = bool(enabled)
    state["registered"] = False
    state["mode"] = "idle"
    state["last_error"] = None
    save_state(state)
    try:
        audit.log_action(
            "DictationHotkeyConfigured",
            agent="voice",
            tool="dictation_hotkey",
            risk_level="low",
            result=state["combo"],
            meta={"enabled": state["enabled"], "registered": False},
        )
    except Exception:
        pass
    return {"ok": True, "state": state}


def start_runner() -> dict[str, Any]:
    global _runner_thread

    state = load_state()
    combo = state.get("combo") or "Ctrl+Alt+Space"

    if _runner_thread and _runner_thread.is_alive():
        return {"ok": True, "state": state, "already_running": True}

    _stop_event.clear()
    _runner_thread = threading.Thread(
        target=_hotkey_message_loop,
        args=(combo,),
        daemon=True,
        name="dictation-hotkey-os",
    )
    _runner_thread.start()

    state["enabled"] = True
    state["runner_active"] = True
    state["mode"] = "os_registered"
    state["last_event"] = {"type": "runner_started", "time": now_iso()}
    state["last_error"] = None
    save_state(state)
    try:
        audit.log_action(
            "DictationHotkeyRunnerStarted",
            agent="voice",
            tool="dictation_hotkey",
            risk_level="low",
            result=combo,
            meta={"registered": True, "mode": "os_registered"},
        )
    except Exception:
        pass
    return {"ok": True, "state": state}


def stop_runner() -> dict[str, Any]:
    global _runner_thread
    _stop_event.set()
    if _runner_thread and _runner_thread.is_alive():
        _runner_thread.join(timeout=2.0)
    _runner_thread = None

    state = load_state()
    state["runner_active"] = False
    state["registered"] = False
    state["mode"] = "idle"
    state["last_event"] = {"type": "runner_stopped", "time": now_iso()}
    save_state(state)
    try:
        audit.log_action(
            "DictationHotkeyRunnerStopped",
            agent="voice",
            tool="dictation_hotkey",
            risk_level="low",
            result=state.get("combo") or "",
            meta={"registered": False},
        )
    except Exception:
        pass
    return {"ok": True, "state": state}


def signal_pressed(source: str = "manual") -> dict[str, Any]:
    state = load_state()
    if not state.get("runner_active"):
        state["last_error"] = "hotkey runner is not active"
        save_state(state)
        return {"ok": False, "error": state["last_error"], "state": state}
    state["last_event"] = {
        "type": "hotkey_pressed",
        "source": source,
        "time": now_iso(),
        "combo": state.get("combo"),
    }
    save_state(state)
    try:
        audit.log_action(
            "DictationHotkeyPressed",
            agent="voice",
            tool="dictation_hotkey",
            risk_level="low",
            result=state.get("combo") or "",
            meta={"source": source, "mode": state.get("mode")},
        )
    except Exception:
        pass
    return {"ok": True, "state": state, "event": state["last_event"]}


def status() -> dict[str, Any]:
    state = load_state()
    alive = bool(_runner_thread and _runner_thread.is_alive())
    return {
        "ok": True,
        "state": state,
        "thread_alive": alive,
        "message": f"OS hotkey {'active' if alive else 'not running'} — combo: {state.get('combo')}",
    }
