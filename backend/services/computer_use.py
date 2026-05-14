from __future__ import annotations

import base64
import io
from typing import Any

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


def screenshot() -> dict[str, Any]:
    _require_pyautogui()
    import PIL.Image  # type: ignore
    img = pyautogui.screenshot()
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    log("INFO", "computer_use.screenshot")
    return {"format": "png", "data": b64, "width": img.width, "height": img.height}


def click(x: int, y: int, button: str = "left") -> dict[str, Any]:
    _require_pyautogui()
    pyautogui.click(x, y, button=button)
    log("INFO", "computer_use.click", x=x, y=y, button=button)
    return {"ok": True, "x": x, "y": y, "button": button}


def type_text(text: str) -> dict[str, Any]:
    _require_pyautogui()
    pyautogui.typewrite(text, interval=0.03)
    log("INFO", "computer_use.type", length=len(text))
    return {"ok": True, "length": len(text)}


def scroll(x: int, y: int, clicks: int) -> dict[str, Any]:
    _require_pyautogui()
    pyautogui.scroll(clicks, x=x, y=y)
    log("INFO", "computer_use.scroll", x=x, y=y, clicks=clicks)
    return {"ok": True, "x": x, "y": y, "clicks": clicks}


def hotkey(*keys: str) -> dict[str, Any]:
    _require_pyautogui()
    pyautogui.hotkey(*keys)
    log("INFO", "computer_use.hotkey", keys=list(keys))
    return {"ok": True, "keys": list(keys)}


def move(x: int, y: int) -> dict[str, Any]:
    _require_pyautogui()
    pyautogui.moveTo(x, y, duration=0.2)
    return {"ok": True, "x": x, "y": y}
