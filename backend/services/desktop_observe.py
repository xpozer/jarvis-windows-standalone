from __future__ import annotations

import ctypes
import ctypes.wintypes
import os
from datetime import datetime, timezone
from typing import Any


def _get_process_name(pid: int, kernel32: Any) -> str:
    try:
        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        h_process = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if not h_process:
            return ""
        path_buf = ctypes.create_unicode_buffer(1024)
        size = ctypes.wintypes.DWORD(1024)
        if kernel32.QueryFullProcessImageNameW(h_process, 0, path_buf, ctypes.byref(size)):
            name = os.path.basename(path_buf.value)
        else:
            name = ""
        kernel32.CloseHandle(h_process)
        return name
    except Exception:
        return ""


def list_windows(limit: int = 50) -> list[dict[str, Any]]:
    try:
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
    except AttributeError:
        return []

    results: list[dict[str, Any]] = []
    EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.wintypes.HWND, ctypes.wintypes.LPARAM)

    def _callback(hwnd: int, lparam: int) -> bool:
        if len(results) >= limit:
            return False
        if not user32.IsWindowVisible(hwnd):
            return True
        length = user32.GetWindowTextLengthW(hwnd)
        if length == 0:
            return True
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value.strip()
        if not title:
            return True

        pid = ctypes.wintypes.DWORD(0)
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        pid_val = pid.value

        results.append({
            "hwnd": hwnd,
            "title": title,
            "pid": pid_val,
            "process": _get_process_name(pid_val, kernel32),
        })
        return True

    try:
        user32.EnumWindows(EnumWindowsProc(_callback), 0)
    except Exception:
        pass

    return results[:limit]


def active_window() -> dict[str, Any]:
    try:
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
    except AttributeError:
        return {}

    try:
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return {}

        length = user32.GetWindowTextLengthW(hwnd)
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        title = buf.value.strip()

        pid = ctypes.wintypes.DWORD(0)
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        pid_val = pid.value

        return {
            "hwnd": hwnd,
            "title": title,
            "pid": pid_val,
            "process": _get_process_name(pid_val, kernel32),
        }
    except Exception:
        return {}


def screenshot_meta() -> dict[str, Any]:
    SM_CXSCREEN = 0
    SM_CYSCREEN = 1
    try:
        user32 = ctypes.windll.user32
        width = user32.GetSystemMetrics(SM_CXSCREEN)
        height = user32.GetSystemMetrics(SM_CYSCREEN)
    except AttributeError:
        width = 0
        height = 0

    return {
        "screen_width": width,
        "screen_height": height,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "note": "Kein Screenshot-Inhalt. Nur Bildschirmgroesse und Metadaten.",
    }
