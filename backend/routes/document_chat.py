from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, File, HTTPException, Request, UploadFile
from services import document_chat

router = APIRouter(prefix="/document-chat", tags=["document-chat"])


async def read_body(req: Request) -> dict:
    try:
        body = await req.json()
    except Exception:
        return {}
    return body if isinstance(body, dict) else {}


@router.get("/status")
def api_document_chat_status():
    docs = document_chat.list_documents()
    return {
        "ok": True,
        "document_count": len(docs.get("documents") or []),
        "chunk_count": docs.get("chunk_count", 0),
        "max_upload_bytes": document_chat.MAX_UPLOAD_BYTES,
        "allowed_suffixes": sorted(document_chat.ALLOWED_SUFFIXES),
    }


@router.post("/documents")
async def api_document_chat_ingest(
    file: Annotated[UploadFile, File(...)],
    workspace_id: str = "",
):
    raw = await file.read()
    result = document_chat.ingest_file(
        file.filename or "upload.txt",
        raw,
        file.content_type,
        workspace_id=workspace_id or None,
    )
    if not result.get("ok"):
        raise HTTPException(status_code=400, detail=result)
    return result


@router.get("/documents")
def api_document_chat_documents():
    return document_chat.list_documents()


@router.post("/ask")
async def api_document_chat_ask(req: Request):
    body = await read_body(req)
    result = document_chat.ask(
        str(body.get("question") or ""),
        limit=int(body.get("limit") or document_chat.MAX_CONTEXT_CHUNKS),
        workspace_id=str(body.get("workspace_id") or "") or None,
    )
    if not result.get("ok"):
        raise HTTPException(status_code=400, detail=result.get("error") or "question failed")
    return result


@router.delete("/index")
def api_document_chat_reset():
    return document_chat.reset_index()
