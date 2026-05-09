"""Wake-Word Detection via openWakeWord — lokal, offline, FOSS.

Architektur:
- Backend hält Mic-Stream (sounddevice) wenn aktiv.
- 80ms int16-Chunks gehen an openwakeword.Model.predict().
- Bei Trigger: nächste 5 Sekunden capturen, in WAV wandeln, an Whisper.
- Events landen auf realtime_bus 'wake'-Channel.
"""
from __future__ import annotations

import asyncio
import io
import logging
import threading
import time
import wave
from typing import Optional

log = logging.getLogger("wake_word")

DEFAULT_MODEL = "hey_jarvis_v0.1"
DEFAULT_THRESHOLD = 0.5
SAMPLE_RATE = 16000
CHUNK_SAMPLES = 1280  # 80ms at 16 kHz
SPEECH_CAPTURE_SECONDS = 5.0
MIN_TRIGGER_INTERVAL = 2.0  # seconds — throttle False-Positives

_AVAILABLE: Optional[bool] = None
_LOAD_ERROR: Optional[str] = None
_TASK: Optional[asyncio.Task] = None
_RUNNING = False
_LAST_TRIGGER: float = 0.0
_THRESHOLD = DEFAULT_THRESHOLD
_LOCK = threading.Lock()


def is_available() -> bool:
    """Check if both openwakeword and sounddevice are importable."""
    global _AVAILABLE, _LOAD_ERROR
    if _AVAILABLE is not None:
        return _AVAILABLE
    try:
        import openwakeword  # noqa: F401
        import sounddevice  # noqa: F401
        _AVAILABLE = True
    except Exception as exc:
        _AVAILABLE = False
        _LOAD_ERROR = f"{type(exc).__name__}: {exc}"
    return _AVAILABLE


def get_load_error() -> Optional[str]:
    return _LOAD_ERROR


def status_dict() -> dict:
    return {
        "available": is_available(),
        "load_error": _LOAD_ERROR,
        "running": _RUNNING,
        "model": DEFAULT_MODEL,
        "threshold": _THRESHOLD,
        "sample_rate": SAMPLE_RATE,
    }


def set_threshold(value: float) -> None:
    global _THRESHOLD
    _THRESHOLD = max(0.1, min(0.95, float(value)))


async def _wake_loop() -> None:
    """Background loop: capture mic, run wake-word detection, dispatch on trigger."""
    global _RUNNING, _LAST_TRIGGER

    try:
        from openwakeword.model import Model
        import sounddevice as sd
        import numpy as np
    except Exception as exc:
        log.error("wake_word: deps not loadable: %s", exc)
        _RUNNING = False
        return

    log.info("wake_word: loading model %s", DEFAULT_MODEL)
    try:
        model = Model(wakeword_models=[DEFAULT_MODEL])
    except Exception as exc:
        log.error("wake_word: model load failed: %s", exc)
        _RUNNING = False
        return

    # Use a thread-safe queue so sounddevice callback (separate thread) can hand chunks to asyncio loop
    audio_q: asyncio.Queue = asyncio.Queue(maxsize=50)
    loop = asyncio.get_running_loop()

    def _audio_callback(indata, frames, time_info, status):  # noqa: ARG001
        if status:
            log.debug("wake_word: sd status: %s", status)
        # Copy because indata buffer is reused
        chunk = bytes(indata)
        try:
            loop.call_soon_threadsafe(audio_q.put_nowait, chunk)
        except asyncio.QueueFull:
            pass  # drop on backpressure

    try:
        stream = sd.RawInputStream(
            samplerate=SAMPLE_RATE,
            blocksize=CHUNK_SAMPLES,
            channels=1,
            dtype="int16",
            callback=_audio_callback,
        )
        stream.start()
    except Exception as exc:
        log.error("wake_word: mic stream open failed: %s", exc)
        _RUNNING = False
        return

    log.info("wake_word: listening (threshold=%.2f)", _THRESHOLD)

    # Notify channel: 'started'
    try:
        from services import realtime_bus
        realtime_bus.publish_sync("wake", {"type": "started", "model": DEFAULT_MODEL, "threshold": _THRESHOLD})
    except Exception:
        pass

    capturing = False
    capture_buf: list[bytes] = []
    capture_until: float = 0.0

    try:
        while _RUNNING:
            try:
                chunk = await asyncio.wait_for(audio_q.get(), timeout=0.5)
            except asyncio.TimeoutError:
                continue

            # If we're in capture mode, accumulate and finalize when window is over
            if capturing:
                capture_buf.append(chunk)
                if time.time() >= capture_until:
                    # Finalize: assemble WAV, transcribe
                    capturing = False
                    asyncio.create_task(_finalize_capture(b"".join(capture_buf)))
                    capture_buf = []
                continue

            # Predict on chunk (need numpy int16 array)
            try:
                samples = np.frombuffer(chunk, dtype=np.int16)
                scores = model.predict(samples)
            except Exception as exc:
                log.warning("wake_word: predict failed: %s", exc)
                continue

            score = float(scores.get(DEFAULT_MODEL, 0.0))
            if score >= _THRESHOLD:
                now = time.time()
                if now - _LAST_TRIGGER < MIN_TRIGGER_INTERVAL:
                    continue
                _LAST_TRIGGER = now
                log.info("wake_word: TRIGGER score=%.3f", score)
                # Notify
                try:
                    from services import realtime_bus
                    realtime_bus.publish_sync("wake", {"type": "trigger", "score": score, "ts": now})
                    realtime_bus.publish_sync("orb-state", {"state": "listening", "duration_ms": int(SPEECH_CAPTURE_SECONDS * 1000), "reason": "wake:trigger"})
                except Exception:
                    pass
                try:
                    import audit_log
                    audit_log.log_action(action="voice.wake.trigger", agent="voice", tool="openwakeword", risk_level="low", result=f"score={score:.3f}")
                except Exception:
                    pass
                # Begin capture window
                capturing = True
                capture_buf = []
                capture_until = now + SPEECH_CAPTURE_SECONDS
    finally:
        try:
            stream.stop()
            stream.close()
        except Exception:
            pass
        try:
            from services import realtime_bus
            realtime_bus.publish_sync("wake", {"type": "stopped"})
        except Exception:
            pass
        log.info("wake_word: stopped")


async def _finalize_capture(pcm_bytes: bytes) -> None:
    """Wrap PCM into WAV, run Whisper, publish transcript event."""
    try:
        # Build WAV in-memory
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)  # int16
            wav.setframerate(SAMPLE_RATE)
            wav.writeframes(pcm_bytes)
        wav_bytes = buf.getvalue()

        from services import whisper_stt
        if not whisper_stt.is_available():
            log.warning("wake_word: whisper not available, skipping transcript")
            return

        loop = asyncio.get_running_loop()
        result = await loop.run_in_executor(None, whisper_stt.transcribe, wav_bytes, "de")
        text = (result.get("text") or "").strip()
        log.info("wake_word: transcript=%r", text)
        try:
            from services import realtime_bus
            realtime_bus.publish_sync("wake", {"type": "transcript", "text": text, "ts": time.time()})
        except Exception:
            pass
        try:
            import audit_log
            audit_log.log_action(action="voice.wake.transcript", agent="voice", tool="whisper", risk_level="low", result=text[:120])
        except Exception:
            pass
    except Exception as exc:
        log.error("wake_word: finalize failed: %s", exc)


def start() -> dict:
    """Start the wake-word loop. Idempotent."""
    global _RUNNING, _TASK
    if _RUNNING:
        return {"ok": True, "already_running": True, **status_dict()}
    if not is_available():
        return {"ok": False, "error": "wake-word deps not installed", "load_error": _LOAD_ERROR}
    _RUNNING = True
    try:
        _TASK = asyncio.create_task(_wake_loop())
    except RuntimeError:
        # No running loop — caller must invoke from async context
        _RUNNING = False
        return {"ok": False, "error": "no event loop running"}
    return {"ok": True, **status_dict()}


def stop() -> dict:
    """Stop the wake-word loop. Idempotent."""
    global _RUNNING, _TASK
    _RUNNING = False
    _TASK = None
    return {"ok": True, **status_dict()}
