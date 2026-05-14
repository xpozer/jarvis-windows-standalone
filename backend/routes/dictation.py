from __future__ import annotations

from fastapi import APIRouter, File, HTTPException, Request, UploadFile

from services import dictation, dictation_hotkey

router = APIRouter(prefix="/dictation", tags=["dictation"])


async def read_body(req: Request) -> dict:
    try:
        body = await req.json()
    except Exception:
        return {}
    return body if isinstance(body, dict) else {}


@router.get("/status")
def api_dictation_status():
    data = dictation.status()
    data["hotkey_runner"] = dictation_hotkey.status().get("state")
    return data


@router.post("/start")
async def api_dictation_start(req: Request):
    body = await read_body(req)
    return dictation.start_session(source=str(body.get("source") or "manual"))


@router.post("/stop")
async def api_dictation_stop(req: Request):
    body = await read_body(req)
    return dictation.stop_session(transcript=str(body.get("transcript") or ""))


@router.post("/hotkey")
async def api_dictation_hotkey(req: Request):
    body = await read_body(req)
    hotkey_result = dictation.update_hotkey(body)
    runner = dictation_hotkey.configure(
        combo=str(body.get("combo") or "").strip() or None,
        enabled=bool(body.get("enabled")) if "enabled" in body else None,
    )
    runner["hotkey"] = hotkey_result.get("hotkey")
    runner["dictation_state"] = hotkey_result.get("state")
    return runner


@router.get("/hotkey-runner/status")
def api_dictation_hotkey_runner_status():
    return dictation_hotkey.status()


@router.post("/hotkey-runner/start")
def api_dictation_hotkey_runner_start():
    return dictation_hotkey.start_runner()


@router.post("/hotkey-runner/stop")
def api_dictation_hotkey_runner_stop():
    return dictation_hotkey.stop_runner()


@router.post("/hotkey-runner/signal")
async def api_dictation_hotkey_runner_signal(req: Request):
    body = await read_body(req)
    result = dictation_hotkey.signal_pressed(source=str(body.get("source") or "manual"))
    if not result.get("ok"):
        raise HTTPException(status_code=409, detail=result)
    dictation.start_session(source="hotkey_runner")
    return result


@router.post("/transcribe")
async def api_dictation_transcribe(
    audio: UploadFile = File(...),
    language: str = "de",
    target: str = "clipboard",
):
    from services import whisper_stt

    if not whisper_stt.is_available():
        raise HTTPException(
            status_code=503,
            detail={
                "error": "faster-whisper not installed",
                "hint": "pip install faster-whisper av",
                "review_policy": "manual transcript draft is still available through /dictation/drafts",
            },
        )

    data = await audio.read()
    if not data:
        raise HTTPException(status_code=400, detail="empty audio body")

    try:
        transcript = whisper_stt.transcribe(data, language=language or None)
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail={
                "error": "transcription failed",
                "message": str(exc),
                "load_error": whisper_stt.get_load_error(),
            },
        )

    text = str(transcript.get("text") or "").strip()
    if not text:
        raise HTTPException(status_code=422, detail="transcription returned no text")

    draft_result = dictation.create_draft(text=text, source="whisper", target=target or "clipboard")
    if not draft_result.get("ok"):
        raise HTTPException(status_code=500, detail=draft_result.get("error") or "draft creation failed")

    dictation.stop_session(transcript=text)
    return {
        "ok": True,
        "transcript": transcript,
        "draft": draft_result.get("draft"),
        "state": draft_result.get("state"),
        "review_policy": "clipboard_review",
    }


@router.get("/drafts")
def api_dictation_drafts(limit: int = 20):
    return {"ok": True, "drafts": dictation.list_drafts(limit)}


@router.post("/drafts")
async def api_dictation_create_draft(req: Request):
    body = await read_body(req)
    text = str(body.get("text") or body.get("transcript") or "").strip()
    result = dictation.create_draft(
        text=text,
        source=str(body.get("source") or "manual"),
        target=str(body.get("target") or "clipboard"),
    )
    if not result.get("ok"):
        raise HTTPException(status_code=400, detail=result.get("error") or "draft failed")
    return result


@router.post("/drafts/{draft_id}/insert-plan")
async def api_dictation_create_insert_plan(draft_id: str, req: Request):
    body = await read_body(req)
    result = dictation.create_insert_plan(
        draft_id=draft_id,
        target_app=str(body.get("target_app") or "active_app"),
        method=str(body.get("method") or "clipboard_review"),
    )
    if not result.get("ok"):
        raise HTTPException(status_code=404, detail=result.get("error") or "draft not found")
    return result


@router.post("/insert-plans/{plan_id}/approval")
async def api_dictation_request_insert_plan_approval(plan_id: str, req: Request):
    body = await read_body(req)
    result = dictation.request_insert_plan_approval(
        plan_id=plan_id,
        reason=str(body.get("reason") or ""),
    )
    if not result.get("ok"):
        raise HTTPException(status_code=404, detail=result.get("error") or "insert plan not found")
    return result


@router.post("/insert-plans/{plan_id}/execute-clipboard")
def api_dictation_execute_clipboard_plan(plan_id: str):
    result = dictation.execute_approved_clipboard_plan(plan_id)
    if not result.get("ok"):
        raise HTTPException(status_code=409, detail=result)
    return result


@router.get("/insert-plans")
def api_dictation_insert_plans(limit: int = 20):
    return {"ok": True, "plans": dictation.list_insert_plans(limit)}


@router.post("/drafts/{draft_id}/inserted")
async def api_dictation_mark_inserted(draft_id: str, req: Request):
    body = await read_body(req)
    result = dictation.mark_inserted(draft_id, method=str(body.get("method") or "clipboard_review"))
    if not result.get("ok"):
        raise HTTPException(status_code=404, detail=result.get("error") or "draft not found")
    return result


@router.delete("/drafts")
def api_dictation_clear_drafts():
    return dictation.clear_drafts()
