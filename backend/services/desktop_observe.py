from __future__ import annotations

import ctypes
import ctypes.wintypes
import os
from datetime import datetime, timezone
from typing import Any


def list_windows(limit: int = 50) -> list[dict[str, Any]]:
    """Listet sichtbare Fenster mit Titel, PID und Prozessname (read-only)."""
    try:
        user32 = ctypes.windll.user32
        psapi = ctypes.windll.psapi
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

        process_name = ""
        try:
            PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
            h_process = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid_val)
            if h_process:
                path_buf = ctypes.create_unicode_buffer(1024)
                size = ctypes.wintypes.DWORD(1024)
                if kernel32.QueryFullProcessImageNameW(h_process, 0, path_buf, ctypes.byref(size)):
                    process_name = os.path.basename(path_buf.value)
                kernel32.CloseHandle(h_process)
        except Exception:
            pass

        results.append({
            "hwnd": hwnd,
            "title": title,
            "pid": pid_val,
            "process": process_name,
        })
        return True

    try:
        user32.EnumWindows(EnumWindowsProc(_callback), 0)
    except Exception:
        pass

    return results[:limit]


def active_window() -> dict[str, Any]:
    """Gibt das aktuell aktive Vordergrund-Fenster zurück (read-only)."""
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

        process_name = ""
        try:
            PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
            h_process = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid_val)
            if h_process:
                path_buf = ctypes.create_unicode_buffer(1024)
                size = ctypes.wintypes.DWORD(1024)
                if kernel32.QueryFullProcessImageNameW(h_process, 0, path_buf, ctypes.byref(size)):
                    process_name = os.path.basename(path_buf.value)
                kernel32.CloseHandle(h_process)
        except Exception:
            pass

        return {
            "hwnd": hwnd,
            "title": title,
            "pid": pid_val,
            "process": process_name,
        }
    except Exception:
        return {}


def screenshot_meta() -> dict[str, Any]:
    """Liefert Bildschirmgröße und Zeitstempel. Kein Screenshot-Inhalt."""
    try:
        user32 = ctypes.windll.user32
        SM_CXSCREEN = 0
        SM_CYSCREEN = 1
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
