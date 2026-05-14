from __future__ import annotations

import uuid
from contextlib import suppress
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import audit_log as audit
from utils import read_json, write_json

from config import DATA_DIR, DEFAULT_MODEL
from services import _runtime as core
from services.llm_client import call_llm

DOCUMENT_CHAT_DIR = DATA_DIR / "document_chat"
DOCUMENT_CHAT_UPLOADS = DOCUMENT_CHAT_DIR / "uploads"
DOCUMENT_CHAT_INDEX_FILE = DOCUMENT_CHAT_DIR / "index.json"
DOCUMENT_CHAT_DIR.mkdir(parents=True, exist_ok=True)
DOCUMENT_CHAT_UPLOADS.mkdir(parents=True, exist_ok=True)

MAX_UPLOAD_BYTES = 25 * 1024 * 1024
CHUNK_SIZE = 1400
CHUNK_OVERLAP = 180
MAX_CONTEXT_CHUNKS = 8

ALLOWED_SUFFIXES = {
    ".txt",
    ".md",
    ".log",
    ".csv",
    ".json",
    ".py",
    ".ps1",
    ".bat",
    ".ts",
    ".tsx",
    ".js",
    ".css",
    ".html",
    ".docx",
    ".pdf",
}


def now_iso() -> str:
    return datetime.now(UTC).isoformat()


def safe_filename(name: str) -> str:
    original = Path(name or "upload.txt").name
    cleaned = "".join(ch if ch.isalnum() or ch in ".-_ ()" else "_" for ch in original).strip()
    return cleaned or "upload.txt"


def load_index() -> dict[str, Any]:
    data = read_json(DOCUMENT_CHAT_INDEX_FILE, {})
    if not isinstance(data, dict):
        data = {}
    data.setdefault("documents", [])
    data.setdefault("chunks", [])
    return data


def save_index(index: dict[str, Any]) -> None:
    index["documents"] = list(index.get("documents") or [])[:500]
    index["chunks"] = list(index.get("chunks") or [])[:10000]
    write_json(DOCUMENT_CHAT_INDEX_FILE, index)


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    clean = "\n".join(line.rstrip() for line in (text or "").replace("\r", "").split("\n"))
    clean = clean.strip()
    if not clean:
        return []
    chunks: list[str] = []
    start = 0
    while start < len(clean):
        end = min(len(clean), start + chunk_size)
        piece = clean[start:end].strip()
        if piece:
            chunks.append(piece)
        if end >= len(clean):
            break
        start = max(0, end - overlap)
    return chunks


def extract_keywords(query: str) -> set[str]:
    stop = {
        "der",
        "die",
        "das",
        "und",
        "oder",
        "was",
        "wie",
        "wo",
        "wer",
        "warum",
        "ist",
        "sind",
        "ein",
        "eine",
        "mit",
        "für",
        "von",
        "auf",
        "im",
        "in",
        "to",
        "the",
        "and",
        "or",
        "what",
        "how",
        "why",
        "is",
        "are",
        "a",
        "an",
        "of",
        "for",
        "with",
    }
    words = []
    for raw in (query or "").lower().replace("?", " ").replace(",", " ").replace(".", " ").split():
        word = "".join(ch for ch in raw if ch.isalnum() or ch in "äöüß")
        if len(word) >= 3 and word not in stop:
            words.append(word)
    return set(words)


def score_chunk(query: str, chunk: dict[str, Any]) -> int:
    keywords = extract_keywords(query)
    text = str(chunk.get("text") or "").lower()
    title = str(chunk.get("filename") or "").lower()
    score = 0
    for keyword in keywords:
        score += text.count(keyword)
        if keyword in title:
            score += 3
    return score


def search_chunks(
    query: str,
    limit: int = MAX_CONTEXT_CHUNKS,
    workspace_id: str | None = None,
) -> list[dict[str, Any]]:
    index = load_index()
    chunks = list(index.get("chunks") or [])
    workspace = str(workspace_id or "").strip()
    if workspace:
        chunks = [chunk for chunk in chunks if str(chunk.get("workspace_id") or "") == workspace]
    ranked = []
    for chunk in chunks:
        score = score_chunk(query, chunk)
        if score > 0:
            item = dict(chunk)
            item["score"] = score
            ranked.append(item)
    ranked.sort(
        key=lambda item: (int(item.get("score") or 0), str(item.get("created_at") or "")),
        reverse=True,
    )
    if ranked:
        return ranked[: max(1, min(limit, 20))]
    return chunks[: max(1, min(limit, 20))]


def ingest_file(
    filename: str,
    raw: bytes,
    content_type: str | None = None,
    workspace_id: str | None = None,
) -> dict[str, Any]:
    if len(raw) > MAX_UPLOAD_BYTES:
        return {"ok": False, "error": "file too large", "max_bytes": MAX_UPLOAD_BYTES}
    safe_name = safe_filename(filename)
    suffix = Path(safe_name).suffix.lower()
    if suffix and suffix not in ALLOWED_SUFFIXES:
        return {
            "ok": False,
            "error": "unsupported file type",
            "suffix": suffix,
            "allowed": sorted(ALLOWED_SUFFIXES),
        }

    document_id = str(uuid.uuid4())
    target = DOCUMENT_CHAT_UPLOADS / f"{document_id}_{safe_name}"
    target.write_bytes(raw)
    try:
        extracted = core.extract_text_from_upload(safe_name, raw)
    except Exception as exc:
        extracted = f"[Text extraction failed: {exc}]"
    chunks = chunk_text(extracted)
    document = {
        "id": document_id,
        "filename": safe_name,
        "workspace_id": str(workspace_id or "").strip() or None,
        "path": str(target),
        "content_type": content_type,
        "size_bytes": len(raw),
        "extracted_chars": len(extracted),
        "chunk_count": len(chunks),
        "created_at": now_iso(),
        "text_preview": extracted[:1200],
    }
    index = load_index()
    index["documents"].insert(0, document)
    for i, text in enumerate(chunks):
        index["chunks"].append(
            {
                "id": f"{document_id}:{i}",
                "document_id": document_id,
                "workspace_id": str(workspace_id or "").strip() or None,
                "filename": safe_name,
                "chunk_index": i,
                "text": text,
                "created_at": document["created_at"],
            }
        )
    save_index(index)
    with suppress(Exception):
        audit.log_action(
            "DocumentChatIngested",
            agent="document_chat",
            tool="document_chat",
            risk_level="low",
            result=safe_name,
            meta={"document_id": document_id, "chunks": len(chunks), "size_bytes": len(raw)},
        )
    return {"ok": True, "document": document, "chunks_created": len(chunks)}


def list_documents() -> dict[str, Any]:
    index = load_index()
    return {
        "ok": True,
        "documents": index.get("documents") or [],
        "chunk_count": len(index.get("chunks") or []),
    }


def build_context(chunks: list[dict[str, Any]]) -> str:
    lines = []
    for idx, chunk in enumerate(chunks, 1):
        lines.append(
            f"[S{idx}] {chunk.get('filename')} chunk {chunk.get('chunk_index')}\n{chunk.get('text')}"
        )
    return "\n\n".join(lines)


def fallback_answer(question: str, chunks: list[dict[str, Any]]) -> str:
    if not chunks:
        return "Ich habe noch keine passenden Dokumentstellen gefunden. Lade zuerst ein Dokument hoch oder stelle die Frage konkreter."
    sources = ", ".join(f"S{i+1}" for i in range(min(len(chunks), 4)))
    return (
        "Ich habe passende Stellen gefunden, aber der LLM Provider war nicht erreichbar. "
        f"Relevante Quellen: {sources}.\n\n"
        + "\n\n".join(
            f"[S{i+1}] {chunk.get('filename')}: {str(chunk.get('text') or '')[:500]}"
            for i, chunk in enumerate(chunks[:4])
        )
    )


def ask(
    question: str,
    limit: int = MAX_CONTEXT_CHUNKS,
    workspace_id: str | None = None,
) -> dict[str, Any]:
    query = str(question or "").strip()
    if not query:
        return {"ok": False, "error": "question is required"}
    chunks = search_chunks(query, limit=limit, workspace_id=workspace_id)
    sources = [
        {
            "source_id": f"S{i+1}",
            "document_id": chunk.get("document_id"),
            "workspace_id": chunk.get("workspace_id"),
            "filename": chunk.get("filename"),
            "chunk_index": chunk.get("chunk_index"),
            "score": chunk.get("score", 0),
            "preview": str(chunk.get("text") or "")[:360],
        }
        for i, chunk in enumerate(chunks)
    ]
    context = build_context(chunks)
    messages = [
        {
            "role": "system",
            "content": (
                "You are JARVIS Local Document Chat. Answer using only the provided document context. "
                "If the context is insufficient, say that clearly. Always cite source IDs like [S1] or [S2]. "
                "Answer in the same language as the user's question."
            ),
        },
        {"role": "user", "content": f"Question:\n{query}\n\nDocument context:\n{context}"},
    ]
    try:
        answer = str(call_llm(messages, DEFAULT_MODEL, temperature=0.15, stream=False)).strip()
    except Exception:
        answer = fallback_answer(query, chunks)
    with suppress(Exception):
        audit.log_action(
            "DocumentChatAsked",
            agent="document_chat",
            tool="document_chat",
            risk_level="low",
            result=query[:160],
            meta={"sources": len(sources)},
        )
    return {
        "ok": True,
        "question": query,
        "workspace_id": str(workspace_id or "").strip() or None,
        "answer": answer,
        "sources": sources,
    }


def reset_index() -> dict[str, Any]:
    save_index({"documents": [], "chunks": []})
    with suppress(Exception):
        audit.log_action(
            "DocumentChatIndexReset",
            agent="document_chat",
            tool="document_chat",
            risk_level="medium",
            result="reset",
        )
    return {"ok": True, "documents": [], "chunk_count": 0}
