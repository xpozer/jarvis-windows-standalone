from __future__ import annotations

import ctypes
import ctypes.wintypes
import sys
from typing import Any


def get_active_window() -> dict[str, Any]:
    if sys.platform != "win32":
        return {"available": False, "reason": "non-windows"}
    try:
        hwnd = ctypes.windll.user32.GetForegroundWindow()
        if not hwnd:
            return {"available": False, "reason": "no_foreground_window"}

        length = ctypes.windll.user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(length + 1)
        ctypes.windll.user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value.strip()

        pid = ctypes.wintypes.DWORD()
        ctypes.windll.user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))

        app = ""
        try:
            handle = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid.value)
            if handle:
                path_buf = ctypes.create_unicode_buffer(512)
                path_size = ctypes.wintypes.DWORD(512)
                ctypes.windll.kernel32.QueryFullProcessImageNameW(
                    handle, 0, path_buf, ctypes.byref(path_size)
                )
                ctypes.windll.kernel32.CloseHandle(handle)
                exe_path = path_buf.value
                if exe_path:
                    app = exe_path.split("\\")[-1].replace(".exe", "").replace(".EXE", "")
        except Exception:
            pass

        return {"available": True, "app": app or "unknown", "title": title or "", "pid": pid.value}
    except Exception as exc:
        return {"available": False, "reason": str(exc)}


def format_for_prompt(ctx: dict[str, Any]) -> str | None:
    if not ctx.get("available"):
        return None
    app = ctx.get("app", "")
    title = ctx.get("title", "")
    if not app and not title:
        return None
    if app and title:
        return f"Aktive App des Users: {app} — {title}"
    return f"Aktive App des Users: {app or title}"
