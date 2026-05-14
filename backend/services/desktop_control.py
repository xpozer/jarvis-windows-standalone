from __future__ import annotations

import ctypes
import time
from typing import Any


MAX_TEXT_CHARS = 500
ALLOWED_BUTTONS = {"left", "right"}


def validate_click(x: Any, y: Any, button: str = "left") -> tuple[int, int, str]:
    try:
        ix = int(x)
        iy = int(y)
    except (TypeError, ValueError) as exc:
        raise ValueError("Desktop-Koordinaten muessen Zahlen sein.") from exc
    clean_button = (button or "left").strip().lower()
    if ix < 0 or iy < 0:
        raise ValueError("Desktop-Koordinaten duerfen nicht negativ sein.")
    if ix > 100000 or iy > 100000:
        raise ValueError("Desktop-Koordinaten liegen ausserhalb des erlaubten Bereichs.")
    if clean_button not in ALLOWED_BUTTONS:
        raise ValueError("Nur linke oder rechte Maustaste ist erlaubt.")
    return ix, iy, clean_button


def validate_text(text: Any) -> str:
    clean = str(text or "")
    if not clean.strip():
        raise ValueError("Text darf nicht leer sein.")
    if len(clean) > MAX_TEXT_CHARS:
        raise ValueError(f"Text ist zu lang. Maximum: {MAX_TEXT_CHARS} Zeichen.")
    return clean


def click(x: int, y: int, button: str = "left") -> dict[str, Any]:
    ix, iy, clean_button = validate_click(x, y, button)
    try:
        user32 = ctypes.windll.user32
    except AttributeError:
        return {"ok": False, "error": "desktop_control_unsupported", "platform": "non_windows"}

    user32.SetCursorPos(ix, iy)
    down, up = (0x0002, 0x0004) if clean_button == "left" else (0x0008, 0x0010)
    user32.mouse_event(down, 0, 0, 0, 0)
    time.sleep(0.03)
    user32.mouse_event(up, 0, 0, 0, 0)
    return {"ok": True, "action": "desktop.click", "x": ix, "y": iy, "button": clean_button}


def type_text(text: str) -> dict[str, Any]:
    clean = validate_text(text)
    try:
        user32 = ctypes.windll.user32
    except AttributeError:
        return {"ok": False, "error": "desktop_control_unsupported", "platform": "non_windows"}

    KEYEVENTF_UNICODE = 0x0004
    KEYEVENTF_KEYUP = 0x0002

    class KEYBDINPUT(ctypes.Structure):
        _fields_ = [
            ("wVk", ctypes.c_ushort),
            ("wScan", ctypes.c_ushort),
            ("dwFlags", ctypes.c_ulong),
            ("time", ctypes.c_ulong),
            ("dwExtraInfo", ctypes.c_void_p),
        ]

    class INPUT_UNION(ctypes.Union):
        _fields_ = [("ki", KEYBDINPUT)]

    class INPUT(ctypes.Structure):
        _fields_ = [("type", ctypes.c_ulong), ("union", INPUT_UNION)]

    for char in clean:
        code = ord(char)
        down = INPUT(type=1, union=INPUT_UNION(ki=KEYBDINPUT(0, code, KEYEVENTF_UNICODE, 0, None)))
        up = INPUT(
            type=1,
            union=INPUT_UNION(ki=KEYBDINPUT(0, code, KEYEVENTF_UNICODE | KEYEVENTF_KEYUP, 0, None)),
        )
        user32.SendInput(1, ctypes.byref(down), ctypes.sizeof(INPUT))
        user32.SendInput(1, ctypes.byref(up), ctypes.sizeof(INPUT))
    return {"ok": True, "action": "desktop.type_text", "chars": len(clean)}
