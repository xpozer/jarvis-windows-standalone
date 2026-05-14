"""B10.8 — Doctor Tool: unified health check and repair suggestions."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from config import (
    BASE_DIR, DATA_DIR, FRONTEND_DIST, LOG_DIR,
    OLLAMA_BASE, DEFAULT_MODEL,
)
from utils import log

FRONTEND_DIST_PATH = Path(str(FRONTEND_DIST)) if hasattr(FRONTEND_DIST, '__fspath__') else Path(FRONTEND_DIST)


def _cmd(args: list[str], timeout: int = 6) -> tuple[bool, str]:
    try:
        r = subprocess.run(args, capture_output=True, text=True, timeout=timeout, shell=False)
        return r.returncode == 0, (r.stdout + r.stderr).strip()
    except FileNotFoundError:
        return False, f"Befehl nicht gefunden: {args[0]}"
    except subprocess.TimeoutExpired:
        return False, "Timeout"
    except Exception as exc:
        return False, str(exc)


def _ollama_reachable() -> bool:
    import socket
    try:
        socket.create_connection(("127.0.0.1", 11434), timeout=2).close()
        return True
    except OSError:
        return False


def _check_python() -> dict:
    ok = sys.version_info >= (3, 11)
    return {
        "id": "python",
        "label": "Python >= 3.11",
        "ok": ok,
        "detail": f"Python {sys.version.split()[0]}",
        "fix": None if ok else "Python 3.11+ installieren: https://python.org",
    }


def _check_node() -> dict:
    ok, out = _cmd(["node", "--version"])
    version = out.strip() if ok else None
    return {
        "id": "node",
        "label": "Node.js",
        "ok": ok,
        "detail": version or out,
        "fix": None if ok else "Node.js installieren: https://nodejs.org",
    }


def _check_frontend_dist() -> dict:
    index = FRONTEND_DIST_PATH / "index.html"
    ok = index.exists()
    return {
        "id": "frontend_dist",
        "label": "Frontend gebaut (dist/index.html)",
        "ok": ok,
        "detail": str(index) if ok else "dist/index.html fehlt",
        "fix": None if ok else "Frontend bauen: cd frontend && npm install && npm run build",
    }


def _check_data_dir() -> dict:
    ok = DATA_DIR.exists() and DATA_DIR.is_dir()
    return {
        "id": "data_dir",
        "label": "Data-Verzeichnis",
        "ok": ok,
        "detail": str(DATA_DIR),
        "fix": None if ok else f"Verzeichnis anlegen: mkdir {DATA_DIR}",
    }


def _check_log_dir() -> dict:
    ok = LOG_DIR.exists()
    return {
        "id": "log_dir",
        "label": "Log-Verzeichnis",
        "ok": ok,
        "detail": str(LOG_DIR),
        "fix": None if ok else f"Verzeichnis anlegen: mkdir {LOG_DIR}",
    }


def _check_env_file() -> dict:
    env = BASE_DIR / ".env"
    ok = env.exists()
    return {
        "id": "env_file",
        "label": ".env Konfigurationsdatei",
        "ok": ok,
        "detail": str(env) if ok else ".env fehlt",
        "fix": None if ok else "Aus .env.example kopieren: copy .env.example .env",
    }


def _check_ollama() -> dict:
    ok = _ollama_reachable()
    return {
        "id": "ollama",
        "label": "Ollama (Port 11434)",
        "ok": ok,
        "detail": "Erreichbar" if ok else "Nicht erreichbar — Ollama nicht gestartet?",
        "fix": None if ok else "Ollama starten: ollama serve  oder  https://ollama.ai installieren",
    }


def _check_ollama_model() -> dict:
    if not _ollama_reachable():
        return {
            "id": "ollama_model",
            "label": f"Ollama Modell ({DEFAULT_MODEL})",
            "ok": False,
            "detail": "Ollama nicht erreichbar",
            "fix": f"ollama pull {DEFAULT_MODEL}",
        }
    import urllib.request, json as _json
    try:
        with urllib.request.urlopen(f"{OLLAMA_BASE.rstrip('/')}/api/tags", timeout=3) as r:
            data = _json.loads(r.read())
        names = [m.get("name", "") for m in data.get("models", [])]
        ok = any(DEFAULT_MODEL in n for n in names)
        return {
            "id": "ollama_model",
            "label": f"Ollama Modell ({DEFAULT_MODEL})",
            "ok": ok,
            "detail": ", ".join(names[:5]) or "Keine Modelle",
            "fix": None if ok else f"Modell laden: ollama pull {DEFAULT_MODEL}",
        }
    except Exception as exc:
        return {
            "id": "ollama_model",
            "label": f"Ollama Modell ({DEFAULT_MODEL})",
            "ok": False,
            "detail": str(exc),
            "fix": f"ollama pull {DEFAULT_MODEL}",
        }


def run_checks() -> dict:
    checks = [
        _check_python(),
        _check_node(),
        _check_frontend_dist(),
        _check_data_dir(),
        _check_log_dir(),
        _check_env_file(),
        _check_ollama(),
        _check_ollama_model(),
    ]
    passed = sum(1 for c in checks if c["ok"])
    failed = [c for c in checks if not c["ok"]]
    return {
        "total": len(checks),
        "passed": passed,
        "failed_count": len(failed),
        "status": "ok" if not failed else "issues",
        "checks": checks,
        "fixes": [c["fix"] for c in failed if c["fix"]],
    }


def repair_dirs() -> dict:
    created = []
    for d in [DATA_DIR, LOG_DIR]:
        if not d.exists():
            d.mkdir(parents=True, exist_ok=True)
            created.append(str(d))
    return {"created": created, "ok": True}


def copy_env_example() -> dict:
    src = BASE_DIR / ".env.example"
    dst = BASE_DIR / ".env"
    if dst.exists():
        return {"ok": True, "detail": ".env existiert bereits"}
    if not src.exists():
        return {"ok": False, "detail": ".env.example nicht gefunden"}
    shutil.copy(src, dst)
    return {"ok": True, "detail": ".env aus .env.example erstellt"}
