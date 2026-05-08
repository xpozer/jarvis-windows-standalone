"""Piper TTS wrapper — offline neural TTS via ONNX Runtime.

Piper is an optional dependency. If `piper-tts` is not installed, this service
returns is_available()=False and the route layer returns a helpful 503.

Voice models are auto-downloaded from HuggingFace on first use to
runtime_data/piper/voices/.
"""
from __future__ import annotations

import asyncio
import io
import logging
import os
import threading
import urllib.request
from pathlib import Path
from typing import Optional

log = logging.getLogger("piper_tts")

DEFAULT_VOICE = "de_DE-thorsten-medium"

# HuggingFace base for piper-voices (rhasspy)
_HF_BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/main/de/de_DE/thorsten/medium"

VOICE_FILES = {
    "de_DE-thorsten-medium": [
        ("de_DE-thorsten-medium.onnx", f"{_HF_BASE}/de_DE-thorsten-medium.onnx"),
        ("de_DE-thorsten-medium.onnx.json", f"{_HF_BASE}/de_DE-thorsten-medium.onnx.json"),
    ],
}

_AVAILABLE: Optional[bool] = None
_LOAD_ERROR: Optional[str] = None
_VOICE_LOCK = threading.Lock()
_LOADED_VOICES: dict[str, object] = {}  # voice_id -> PiperVoice instance


def _runtime_dir() -> Path:
    """Best-effort runtime data dir at <repo>/runtime_data/piper/voices."""
    here = Path(__file__).resolve()
    # backend/services/piper_tts.py → repo root is parents[2]
    repo_root = here.parents[2]
    base = repo_root / "runtime_data" / "piper" / "voices"
    base.mkdir(parents=True, exist_ok=True)
    return base


def is_pip_installed() -> bool:
    """Check if the piper-tts pip package is importable."""
    global _AVAILABLE, _LOAD_ERROR
    if _AVAILABLE is not None:
        return _AVAILABLE
    try:
        import piper  # noqa: F401
        _AVAILABLE = True
    except Exception as exc:
        _AVAILABLE = False
        _LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    return _AVAILABLE


def is_available() -> bool:
    """Pip package importable AND default voice files locally present (or downloadable)."""
    if not is_pip_installed():
        return False
    return True  # Lazy: downloads on first synthesize call


def get_load_error() -> Optional[str]:
    return _LOAD_ERROR


def _voice_path(voice_id: str) -> Path:
    return _runtime_dir() / f"{voice_id}.onnx"


def voice_files_present(voice_id: str = DEFAULT_VOICE) -> bool:
    files = VOICE_FILES.get(voice_id)
    if not files:
        return False
    base = _runtime_dir()
    return all((base / fname).exists() for fname, _ in files)


def download_voice(voice_id: str = DEFAULT_VOICE) -> bool:
    """Download voice model files from HuggingFace. Returns True on success."""
    files = VOICE_FILES.get(voice_id)
    if not files:
        log.warning("piper: unknown voice %s", voice_id)
        return False
    base = _runtime_dir()
    try:
        for fname, url in files:
            target = base / fname
            if target.exists() and target.stat().st_size > 0:
                continue
            log.info("piper: downloading %s ...", fname)
            with urllib.request.urlopen(url, timeout=60) as resp:
                data = resp.read()
            target.write_bytes(data)
            log.info("piper: downloaded %s (%d bytes)", fname, len(data))
        return True
    except Exception as exc:
        log.error("piper: download failed: %s", exc)
        return False


def _load_voice(voice_id: str):
    """Load (and cache) a PiperVoice instance. Downloads model if missing."""
    with _VOICE_LOCK:
        if voice_id in _LOADED_VOICES:
            return _LOADED_VOICES[voice_id]
        if not voice_files_present(voice_id):
            ok = download_voice(voice_id)
            if not ok:
                raise RuntimeError(f"failed to download Piper voice {voice_id}")
        from piper import PiperVoice  # type: ignore
        path = _voice_path(voice_id)
        log.info("piper: loading voice from %s", path)
        v = PiperVoice.load(str(path))
        _LOADED_VOICES[voice_id] = v
        return v


def synthesize(text: str, voice_id: str = DEFAULT_VOICE) -> bytes:
    """Synthesize text to WAV bytes (PCM 16-bit). Blocking — call from threadpool."""
    if not text or not text.strip():
        return b""
    if not is_pip_installed():
        raise RuntimeError(f"piper-tts not installed: {_LOAD_ERROR}")
    voice = _load_voice(voice_id)
    buf = io.BytesIO()
    # piper-tts API: synthesize_wav(text, wav_file_or_bytes)
    import wave
    with wave.open(buf, "wb") as wav:
        voice.synthesize_wav(text, wav)
    return buf.getvalue()


async def synthesize_async(text: str, voice_id: str = DEFAULT_VOICE) -> bytes:
    """Async wrapper — runs synthesize() in default threadpool."""
    return await asyncio.get_event_loop().run_in_executor(None, synthesize, text, voice_id)


def status_dict() -> dict:
    return {
        "pip_installed": is_pip_installed(),
        "load_error": _LOAD_ERROR,
        "default_voice": DEFAULT_VOICE,
        "voice_files_present": voice_files_present(DEFAULT_VOICE),
        "runtime_dir": str(_runtime_dir()),
    }
