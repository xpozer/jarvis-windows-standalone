from __future__ import annotations

import base64
import io
from typing import Any

import time
import uuid

from utils import log

_PYAUTOGUI_AVAILABLE = False
try:
    import pyautogui  # type: ignore
    _PYAUTOGUI_AVAILABLE = True
    pyautogui.FAILSAFE = True  # move mouse to corner to abort
    pyautogui.PAUSE = 0.1
except ImportError:
    pass


def _require_pyautogui() -> None:
    if not _PYAUTOGUI_AVAILABLE:
        raise RuntimeError("pyautogui not installed. Run: pip install pyautogui pillow")


def available() -> bool:
    return _PYAUTOGUI_AVAILABLE


REQUIRE_APPROVAL = True
_APPROVAL_TTL_S = 120

_PENDING: dict[str, dict] = {}


def _stage(action: str, **kwargs: Any) -> dict[str, Any]:
    action_id = uuid.uuid4().hex[:10]
    _PENDING[action_id] = {
        "action": action,
        "args": kwargs,
        "staged_at": time.time(),
        "expires_at": time.time() + _APPROVAL_TTL_S,
    }
    return {"ok": True, "pending": True, "action_id": action_id, "action": action, "args": kwargs}


def _execute_staged(entry: dict[str, Any]) -> dict[str, Any]:
    action = entry["action"]
    args = entry["args"]
    if action == "click":
        return click(_bypass=True, **args)
    if action == "type":
        return type_text(_bypass=True, **args)
    if action == "scroll":
        return scroll(_bypass=True, **args)
    if action == "hotkey":
        return hotkey(*args["keys"], _bypass=True)
    return {"ok": False, "error": f"unknown staged action: {action}"}


def confirm_action(action_id: str) -> dict[str, Any]:
    entry = _PENDING.pop(action_id, None)
    if not entry:
        return {"ok": False, "error": "action not found or already consumed"}
    if time.time() > entry["expires_at"]:
        return {"ok": False, "error": "action expired (>120s)"}
    return _execute_staged(entry)


def cancel_action(action_id: str) -> dict[str, Any]:
    if _PENDING.pop(action_id, None):
        return {"ok": True, "cancelled": action_id}
    return {"ok": False, "error": "not found"}


def list_pending() -> list[dict[str, Any]]:
    now = time.time()
    expired = [k for k, v in list(_PENDING.items()) if now > v["expires_at"]]
    for k in expired:
        _PENDING.pop(k, None)
    return [{"action_id": k, **v} for k, v in _PENDING.items()]


def screenshot() -> dict[str, Any]:
    _require_pyautogui()
    import PIL.Image  # type: ignore
    img = pyautogui.screenshot()
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    log("INFO", "computer_use.screenshot")
    return {"format": "png", "data": b64, "width": img.width, "height": img.height}


def click(x: int, y: int, button: str = "left", _bypass: bool = False) -> dict[str, Any]:
    _require_pyautogui()
    if REQUIRE_APPROVAL and not _bypass:
        return _stage("click", x=x, y=y, button=button)
    pyautogui.click(x, y, button=button)
    log("INFO", "computer_use.click", x=x, y=y, button=button)
    return {"ok": True, "x": x, "y": y, "button": button}


def type_text(text: str, _bypass: bool = False) -> dict[str, Any]:
    _require_pyautogui()
    if REQUIRE_APPROVAL and not _bypass:
        return _stage("type", text=text)
    pyautogui.typewrite(text, interval=0.03)
    log("INFO", "computer_use.type", length=len(text))
    return {"ok": True, "length": len(text)}


def scroll(x: int, y: int, clicks: int, _bypass: bool = False) -> dict[str, Any]:
    _require_pyautogui()
    if REQUIRE_APPROVAL and not _bypass:
        return _stage("scroll", x=x, y=y, clicks=clicks)
    pyautogui.scroll(clicks, x=x, y=y)
    log("INFO", "computer_use.scroll", x=x, y=y, clicks=clicks)
    return {"ok": True, "x": x, "y": y, "clicks": clicks}


def hotkey(*keys: str, _bypass: bool = False) -> dict[str, Any]:
    _require_pyautogui()
    if REQUIRE_APPROVAL and not _bypass:
        return _stage("hotkey", keys=list(keys))
    pyautogui.hotkey(*keys)
    log("INFO", "computer_use.hotkey", keys=list(keys))
    return {"ok": True, "keys": list(keys)}


def move(x: int, y: int) -> dict[str, Any]:
    _require_pyautogui()
    pyautogui.moveTo(x, y, duration=0.2)
    return {"ok": True, "x": x, "y": y}
