"""edge-tts wrapper — streams MP3 audio for given text using Microsoft Edge's free Neural Voices."""
from __future__ import annotations

import asyncio
from typing import AsyncIterator, Optional

_AVAILABLE: Optional[bool] = None
_LOAD_ERROR: Optional[str] = None

# Default voices (German Neural)
DEFAULT_VOICE = "de-DE-KatjaNeural"
AVAILABLE_VOICES = [
    "de-DE-KatjaNeural",      # warm female
    "de-DE-ConradNeural",     # deeper male, JARVIS-fitting
    "de-DE-AmalaNeural",      # younger female
    "de-DE-BerndNeural",      # mature male
    "de-DE-ChristophNeural",  # warm male
    "de-DE-ElkeNeural",       # mature female
    "de-DE-FlorianMultilingualNeural",
    "de-DE-GiselaNeural",     # child female
    "de-DE-KasperNeural",     # child male
    "de-DE-KillianNeural",
    "de-DE-KlarissaNeural",
    "de-DE-KlausNeural",
    "de-DE-LouisaNeural",
    "de-DE-MajaNeural",
    "de-DE-RalfNeural",
    "de-DE-SeraphinaMultilingualNeural",
    "de-DE-TanjaNeural",
]


def is_available() -> bool:
    global _AVAILABLE, _LOAD_ERROR
    if _AVAILABLE is not None:
        return _AVAILABLE
    try:
        import edge_tts  # noqa: F401
        _AVAILABLE = True
    except Exception as exc:
        _AVAILABLE = False
        _LOAD_ERROR = str(exc)
    return _AVAILABLE


def get_load_error() -> Optional[str]:
    return _LOAD_ERROR


async def synthesize_stream(
    text: str,
    voice: str = DEFAULT_VOICE,
    rate: str = "+0%",
    pitch: str = "+0Hz",
) -> AsyncIterator[bytes]:
    """Yield MP3 audio chunks for given text. Empty text yields nothing."""
    if not text or not text.strip():
        return
    if not is_available():
        raise RuntimeError(f"edge-tts not installed: {_LOAD_ERROR}")
    import edge_tts

    if voice not in AVAILABLE_VOICES:
        voice = DEFAULT_VOICE

    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
    async for chunk in communicate.stream():
        if chunk.get("type") == "audio" and chunk.get("data"):
            yield chunk["data"]


async def synthesize_full(
    text: str,
    voice: str = DEFAULT_VOICE,
    rate: str = "+0%",
    pitch: str = "+0Hz",
) -> bytes:
    """Return full MP3 bytes (collected). Use synthesize_stream for streaming."""
    buf = bytearray()
    async for chunk in synthesize_stream(text=text, voice=voice, rate=rate, pitch=pitch):
        buf.extend(chunk)
    return bytes(buf)
