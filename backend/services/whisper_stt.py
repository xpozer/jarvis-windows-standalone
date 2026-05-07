"""
Lazy Whisper STT wrapper using faster-whisper.

The model is loaded on the first transcription call and cached for the
remainder of the process lifetime. All faster_whisper imports are local
inside functions so the module can be imported even when the optional
dependency is not installed (the endpoint will then return 503).
"""
from __future__ import annotations

import io
import threading
from typing import Any, Optional

_model_lock = threading.Lock()
_model: Any | None = None
_load_error: str | None = None


def is_available() -> bool:
    try:
        import faster_whisper  # noqa: F401
        return True
    except Exception:
        return False


def get_load_error() -> str | None:
    return _load_error


def _load_model_locked(model_name: str = "base", compute_type: str = "int8") -> Any:
    global _model, _load_error
    if _model is not None:
        return _model
    try:
        from faster_whisper import WhisperModel
    except Exception as exc:  # ImportError or runtime error
        _load_error = f"faster-whisper nicht verfuegbar: {exc}"
        raise
    try:
        # device="cpu" + compute_type="int8" gives ~150MB cached model and runs
        # on any modern Windows machine without GPU.
        _model = WhisperModel(model_name, device="cpu", compute_type=compute_type)
        _load_error = None
    except Exception as exc:
        _load_error = f"Whisper-Modell konnte nicht geladen werden: {exc}"
        raise
    return _model


def get_model(model_name: str = "base") -> Any:
    if _model is not None:
        return _model
    with _model_lock:
        return _load_model_locked(model_name=model_name)


def transcribe(audio_bytes: bytes, language: Optional[str] = "de") -> dict:
    """Transcribe a single audio blob. Returns a dict with text/segments/lang."""
    model = get_model()
    buffer = io.BytesIO(audio_bytes)
    segments, info = model.transcribe(
        buffer,
        language=language,
        beam_size=5,
        vad_filter=True,
    )
    seg_list = []
    text_parts: list[str] = []
    for seg in segments:
        seg_list.append(
            {
                "start": float(seg.start),
                "end": float(seg.end),
                "text": seg.text,
            }
        )
        text_parts.append(seg.text)
    return {
        "ok": True,
        "text": "".join(text_parts).strip(),
        "language": info.language,
        "language_probability": float(info.language_probability or 0.0),
        "duration": float(info.duration or 0.0),
        "segments": seg_list,
    }
