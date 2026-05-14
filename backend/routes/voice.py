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


@router.post("/voice/runbook/command")
async def api_voice_runbook_command(req: Request):
    from services import voice_plan_control

    try:
        payload = await req.json()
    except Exception:
        payload = {}
    text = str(payload.get("text") or payload.get("transcript") or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="text fehlt")
    workspace_id = str(payload.get("workspace_id") or "").strip() or None
    return voice_plan_control.handle_command(text, workspace_id=workspace_id)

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
    """List available voices for both engines."""
    from services import edge_tts as edge_tts_svc
    from services import piper_tts as piper_tts_svc
    return {
        "edge": {
            "available": edge_tts_svc.is_available(),
            "default": edge_tts_svc.DEFAULT_VOICE,
            "voices": edge_tts_svc.AVAILABLE_VOICES,
            "load_error": edge_tts_svc.get_load_error(),
        },
        "piper": {
            "available": piper_tts_svc.is_pip_installed(),
            "default": piper_tts_svc.DEFAULT_VOICE,
            "voices": list(piper_tts_svc.VOICE_FILES.keys()),
            "load_error": piper_tts_svc.get_load_error(),
            "voice_files_present": piper_tts_svc.voice_files_present(),
        },
        # Backward compat: expose edge fields at top-level (alte UI Versionen)
        "available": edge_tts_svc.is_available(),
        "default": edge_tts_svc.DEFAULT_VOICE,
        "voices": edge_tts_svc.AVAILABLE_VOICES,
        "load_error": edge_tts_svc.get_load_error(),
    }


@router.get("/voice/tts/engines")
def api_voice_tts_engines():
    """Slim status of both engines."""
    from services import edge_tts as edge_tts_svc
    from services import piper_tts as piper_tts_svc
    return {
        "edge": {
            "available": edge_tts_svc.is_available(),
            "needs_internet": True,
            "default_voice": edge_tts_svc.DEFAULT_VOICE,
        },
        "piper": piper_tts_svc.status_dict() | {"needs_internet": False},
    }


@router.post("/voice/piper/download")
def api_voice_piper_download():
    """Trigger Piper voice model download (HuggingFace)."""
    from services import piper_tts as piper_tts_svc
    if not piper_tts_svc.is_pip_installed():
        raise HTTPException(
            status_code=503,
            detail={
                "error": "piper-tts not installed",
                "hint": "pip install piper-tts (Windows: requires MSVC Build Tools)",
                "load_error": piper_tts_svc.get_load_error(),
            },
        )
    ok = piper_tts_svc.download_voice()
    return {
        "ok": ok,
        "voice_files_present": piper_tts_svc.voice_files_present(),
        "runtime_dir": piper_tts_svc.status_dict()["runtime_dir"],
    }


@router.post("/voice/tts")
async def api_voice_tts(req: Request):
    """Synthesize text to audio. Supports `engine` field: 'edge' | 'piper'.

    Body: {"text": "...", "voice": "...", "rate": "+0%", "pitch": "+0Hz", "engine": "edge"}
    Returns: audio stream (audio/mpeg for edge, audio/wav for piper).
    """
    from services import edge_tts as edge_tts_svc
    from services import piper_tts as piper_tts_svc
    from fastapi.responses import StreamingResponse, Response

    try:
        payload = await req.json()
    except Exception:
        raise HTTPException(status_code=400, detail="invalid JSON body")

    text = (payload.get("text") or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="empty text")
    if len(text) > 4000:
        text = text[:4000]

    engine = (payload.get("engine") or "edge").lower()
    voice = payload.get("voice") or edge_tts_svc.DEFAULT_VOICE
    rate = payload.get("rate") or "+0%"
    pitch = payload.get("pitch") or "+0Hz"

    # ── Audit + Pulse (engine-agnostic) ─────────────────────────────────
    try:
        import audit_log
        audit_log.log_action(
            action="voice.tts",
            agent="voice",
            tool=f"tts:{engine}",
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
                "reason": f"voice:tts:{engine}",
            },
        )
    except Exception:
        pass

    if engine == "piper":
        if not piper_tts_svc.is_pip_installed():
            raise HTTPException(
                status_code=503,
                detail={
                    "error": "piper-tts not installed",
                    "hint": "pip install piper-tts (Windows: MSVC Build Tools nötig)",
                    "load_error": piper_tts_svc.get_load_error(),
                },
            )
        try:
            wav_bytes = await piper_tts_svc.synthesize_async(text, voice_id=piper_tts_svc.DEFAULT_VOICE)
        except Exception as exc:
            raise HTTPException(
                status_code=500,
                detail={"error": "piper synthesize failed", "message": str(exc)},
            )
        return Response(
            content=wav_bytes,
            media_type="audio/wav",
            headers={"Cache-Control": "no-store", "X-TTS-Engine": "piper", "X-TTS-Voice": piper_tts_svc.DEFAULT_VOICE},
        )

    # ── Edge (Default) ─────────────────────────────────────────────────
    if not edge_tts_svc.is_available():
        raise HTTPException(
            status_code=503,
            detail={
                "error": "edge-tts not installed",
                "hint": "pip install edge-tts",
                "load_error": edge_tts_svc.get_load_error(),
            },
        )

    async def gen():
        try:
            async for chunk in edge_tts_svc.synthesize_stream(
                text=text, voice=voice, rate=rate, pitch=pitch
            ):
                yield chunk
        except Exception as exc:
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

    return StreamingResponse(
        gen(),
        media_type="audio/mpeg",
        headers={"Cache-Control": "no-store", "X-TTS-Engine": "edge", "X-TTS-Voice": voice},
    )


@router.get("/voice/wake/status")
def api_voice_wake_status():
    from services import wake_word
    return wake_word.status_dict()


@router.post("/voice/wake/start")
async def api_voice_wake_start(req: Request):
    from services import wake_word
    if not wake_word.is_available():
        raise HTTPException(
            status_code=503,
            detail={
                "error": "wake-word deps not installed",
                "hint": "pip install openwakeword sounddevice",
                "load_error": wake_word.get_load_error(),
            },
        )
    try:
        payload = await req.json()
    except Exception:
        payload = {}
    if "threshold" in payload:
        try:
            wake_word.set_threshold(float(payload["threshold"]))
        except Exception:
            pass
    result = wake_word.start()
    try:
        import audit_log
        audit_log.log_action(action="voice.wake.start", agent="voice", tool="openwakeword", risk_level="low", result=str(result.get("ok", False)))
    except Exception:
        pass
    return result


@router.post("/voice/wake/stop")
def api_voice_wake_stop():
    from services import wake_word
    result = wake_word.stop()
    try:
        import audit_log
        audit_log.log_action(action="voice.wake.stop", agent="voice", tool="openwakeword", risk_level="low", result=str(result.get("ok", False)))
    except Exception:
        pass
    return result
