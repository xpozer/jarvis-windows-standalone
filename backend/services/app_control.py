from __future__ import annotations

import ctypes
import ctypes.wintypes
import os
import re
import subprocess
from typing import Any

_BLOCKED_PROCESSES = frozenset({
    "system.exe", "csrss.exe", "lsass.exe", "winlogon.exe",
    "smss.exe", "wininit.exe", "services.exe",
})


def start_app(path: str, args: list[str] | None = None) -> dict[str, Any]:
    safe = path.strip()
    if not safe:
        return {"ok": False, "error": "Kein Pfad angegeben"}
    try:
        proc = subprocess.Popen([safe] + (args or []))
        return {"ok": True, "pid": proc.pid, "app": os.path.basename(safe)}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def stop_app(name: str) -> dict[str, Any]:
    safe = name.strip()
    if not safe:
        return {"ok": False, "error": "Kein Prozessname angegeben"}
    if not re.match(r"^[\w\-. ]+$", safe):
        return {"ok": False, "error": "Ungültiger Prozessname"}
    if safe.lower() in _BLOCKED_PROCESSES:
        return {"ok": False, "error": f"'{safe}' ist ein geschützter Systemprozess"}
    try:
        result = subprocess.run(
            ["taskkill", "/F", "/IM", safe],
            capture_output=True, text=True, timeout=10,
        )
        return {"ok": result.returncode == 0, "output": result.stdout.strip() or result.stderr.strip()}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def focus_window(title_fragment: str) -> dict[str, Any]:
    from services import desktop_observe
    windows = desktop_observe.list_windows(limit=100)
    target = next(
        (w for w in windows if title_fragment.lower() in w["title"].lower()),
        None,
    )
    if not target:
        return {"ok": False, "error": f"Fenster '{title_fragment}' nicht gefunden"}
    hwnd = target["hwnd"]
    try:
        user32 = ctypes.windll.user32
        user32.ShowWindow(hwnd, 9)  # SW_RESTORE
        user32.SetForegroundWindow(hwnd)
        return {"ok": True, "hwnd": hwnd, "title": target["title"]}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
