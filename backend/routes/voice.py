from __future__ import annotations

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Request, HTTPException, UploadFile, File


from services import voice as voice_service

router = APIRouter()

@router.get("/voice/runtime")
def api_voice_runtime():
    return voice_service.api_voice_runtime()

@router.post("/voice/runtime")
async def api_voice_runtime_save(req: Request):
    return await voice_service.api_voice_runtime_save(req=req)

@router.post("/voice/microphone/enable")
def api_voice_microphone_enable():
    return voice_service.api_voice_microphone_enable()

@router.post("/voice/microphone/disable")
def api_voice_microphone_disable():
    return voice_service.api_voice_microphone_disable()

@router.post("/voice/transcript")
async def api_voice_transcript(req: Request):
    return await voice_service.api_voice_transcript(req=req)

@router.get("/voice/core")
def api_voice_core():
    return voice_service.api_voice_core()

@router.get("/voice/presets")
def api_voice_presets():
    return voice_service.api_voice_presets()

@router.post("/voice/preset/{preset_id}")
def api_voice_apply_preset(preset_id: str):
    return voice_service.api_voice_apply_preset(preset_id=preset_id)

@router.get("/voice/piper/status")
def api_voice_piper_status():
    return voice_service.api_voice_piper_status()

@router.post("/voice/piper/prepare")
def api_voice_piper_prepare():
    return voice_service.api_voice_piper_prepare()

@router.get("/voice/settings")
def api_voice_settings():
    return voice_service.api_voice_settings()

@router.post("/voice/settings")
async def api_voice_settings_save(req: Request):
    return await voice_service.api_voice_settings_save(req=req)


@router.post("/voice/whisper")
async def api_voice_whisper(
    audio: UploadFile = File(...),
    language: str = "de",
):
    from services import whisper_stt

    if not whisper_stt.is_available():
        raise HTTPException(
            status_code=503,
            detail={
                "error": "faster-whisper not installed",
                "hint": "pip install faster-whisper av",
            },
        )

    data = await audio.read()
    if not data:
        raise HTTPException(status_code=400, detail="empty audio body")

    try:
        result = whisper_stt.transcribe(data, language=language or None)
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail={
                "error": "transcription failed",
                "message": str(exc),
                "load_error": whisper_stt.get_load_error(),
            },
        )

    # best-effort audit entry
    try:
        import audit_log
        audit_log.log_action(
            action="voice.transcribe",
            agent="voice",
            tool="whisper",
            risk_level="low",
            result=result.get("text", "")[:120],
        )
    except Exception:
        pass

    try:
        from services import realtime_bus
        realtime_bus.publish_sync(
            "orb-state",
            {
                "state": "speaking",
                "duration_ms": 1200,
                "reason": "voice:transcript",
            },
        )
    except Exception:
        pass

    return result


@router.get("/voice/tts/voices")
def api_voice_tts_voices():
    """List available edge-tts voices."""
    from services import edge_tts as edge_tts_svc
    return {
        "available": edge_tts_svc.is_available(),
        "default": edge_tts_svc.DEFAULT_VOICE,
        "voices": edge_tts_svc.AVAILABLE_VOICES,
        "load_error": edge_tts_svc.get_load_error(),
    }


@router.post("/voice/tts")
async def api_voice_tts(req: Request):
    """Synthesize text to MP3 audio stream using edge-tts.

    Body: {"text": "...", "voice": "de-DE-KatjaNeural", "rate": "+0%", "pitch": "+0Hz"}
    Returns: audio/mpeg streaming response.
    """
    from services import edge_tts as edge_tts_svc
    from fastapi.responses import StreamingResponse

    if not edge_tts_svc.is_available():
        raise HTTPException(
            status_code=503,
            detail={
                "error": "edge-tts not installed",
                "hint": "pip install edge-tts",
                "load_error": edge_tts_svc.get_load_error(),
            },
        )

    try:
        payload = await req.json()
    except Exception:
        raise HTTPException(status_code=400, detail="invalid JSON body")

    text = (payload.get("text") or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="empty text")
    if len(text) > 4000:
        text = text[:4000]

    voice = payload.get("voice") or edge_tts_svc.DEFAULT_VOICE
    rate = payload.get("rate") or "+0%"
    pitch = payload.get("pitch") or "+0Hz"

    async def gen():
        try:
            async for chunk in edge_tts_svc.synthesize_stream(
                text=text, voice=voice, rate=rate, pitch=pitch
            ):
                yield chunk
        except Exception as exc:
            # Log but stop stream silently — client gets truncated audio
            try:
                import audit_log
                audit_log.log_action(
                    action="voice.tts.error",
                    agent="voice",
                    tool="edge-tts",
                    risk_level="low",
                    result=str(exc)[:160],
                )
            except Exception:
                pass

    # best-effort audit + orb pulse
    try:
        import audit_log
        audit_log.log_action(
            action="voice.tts",
            agent="voice",
            tool="edge-tts",
            risk_level="low",
            result=f"{voice}: {text[:80]}",
        )
    except Exception:
        pass

    try:
        from services import realtime_bus
        realtime_bus.publish_sync(
            "orb-state",
            {
                "state": "speaking",
                "duration_ms": min(8000, max(1500, len(text) * 60)),
                "reason": "voice:tts",
            },
        )
    except Exception:
        pass

    return StreamingResponse(
        gen(),
        media_type="audio/mpeg",
        headers={
            "Cache-Control": "no-store",
            "X-TTS-Voice": voice,
        },
    )
