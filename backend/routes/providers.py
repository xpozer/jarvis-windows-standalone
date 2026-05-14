"""B10.1 + B10.2 — Provider health, model list, Ollama discovery, Privacy Mode."""
from __future__ import annotations

import json
import socket
from typing import Any
from urllib import error, request as url_request

from fastapi import APIRouter
from pydantic import BaseModel

from config import DEFAULT_MODEL, LLM_PROVIDER, OLLAMA_BASE, SETTINGS_FILE
from services.llm_router import openrouter_available
from utils import log, read_json, write_json

router = APIRouter(prefix="/api/providers", tags=["providers"])


def _ollama_reachable() -> bool:
    try:
        req = url_request.Request(f"{OLLAMA_BASE.rstrip('/')}/api/tags", method="GET")
        with url_request.urlopen(req, timeout=3):
            return True
    except Exception:
        return False


def _ollama_models() -> list[dict[str, Any]]:
    try:
        req = url_request.Request(f"{OLLAMA_BASE.rstrip('/')}/api/tags", method="GET")
        with url_request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("models", [])
    except Exception:
        return []


def _privacy_mode() -> bool:
    settings = read_json(SETTINGS_FILE, {})
    return bool(settings.get("privacy_mode", False))


@router.get("/health")
def providers_health():
    ollama_ok = _ollama_reachable()
    return {
        "active_provider": LLM_PROVIDER,
        "privacy_mode": _privacy_mode(),
        "providers": {
            "ollama": {
                "available": ollama_ok,
                "base": OLLAMA_BASE,
                "default_model": DEFAULT_MODEL,
            },
            "openrouter": {
                "available": openrouter_available(),
                "key_present": openrouter_available(),
            },
        },
    }


@router.get("/models")
def list_models():
    ollama_models = _ollama_models()
    models = [
        {"id": m.get("name", ""), "provider": "ollama", "size_gb": round(m.get("size", 0) / 1e9, 1)}
        for m in ollama_models
        if m.get("name")
    ]
    if openrouter_available():
        models.append({"id": "openrouter/auto", "provider": "openrouter", "size_gb": None})
    return {"models": models, "default": DEFAULT_MODEL, "provider": LLM_PROVIDER}


class PrivacyModeRequest(BaseModel):
    enabled: bool


@router.post("/privacy-mode")
def set_privacy_mode(req: PrivacyModeRequest):
    settings = read_json(SETTINGS_FILE, {})
    settings["privacy_mode"] = req.enabled
    write_json(SETTINGS_FILE, settings)
    log("INFO", "Privacy Mode", enabled=req.enabled)
    return {"privacy_mode": req.enabled}


@router.get("/hardware-check")
def hardware_check():
    import os
    import platform
    result: dict[str, Any] = {
        "os": platform.system(),
        "cpu_count": os.cpu_count(),
        "ollama_reachable": _ollama_reachable(),
    }
    try:
        import ctypes
        import ctypes.wintypes as wintypes

        class MEMSTATUS(ctypes.Structure):
            _fields_ = [
                ("dwLength", wintypes.DWORD),
                ("dwMemoryLoad", wintypes.DWORD),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]

        mem = MEMSTATUS()
        mem.dwLength = ctypes.sizeof(MEMSTATUS)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
        total_gb = round(mem.ullTotalPhys / 1e9, 1)
        avail_gb = round(mem.ullAvailPhys / 1e9, 1)
        result["ram_total_gb"] = total_gb
        result["ram_available_gb"] = avail_gb
        result["ram_ok_for_7b"] = total_gb >= 8
        result["ram_ok_for_13b"] = total_gb >= 16
    except Exception:
        result["ram_total_gb"] = None

    return result
