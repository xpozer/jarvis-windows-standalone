from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

import audit_log as audit
from config import DATA_DIR, DEFAULT_MODEL
from routes import research as legacy_research
from services import _runtime as core
from services.llm_client import call_llm
from utils import read_json, write_json

RESEARCH_DIR = DATA_DIR / "research"
RESEARCH_HISTORY_FILE = RESEARCH_DIR / "history.json"
RESEARCH_DIR.mkdir(parents=True, exist_ok=True)

MAX_RESULTS = 10
MAX_HISTORY = 200


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def load_history() -> list[dict[str, Any]]:
    data = read_json(RESEARCH_HISTORY_FILE, [])
    return data if isinstance(data, list) else []


def save_history(items: list[dict[str, Any]]) -> None:
    write_json(RESEARCH_HISTORY_FILE, items[:MAX_HISTORY])


def normalize_sources(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    sources = []
    seen: set[str] = set()
    for idx, item in enumerate(results, 1):
        url = str(item.get("url") or "").strip()
        title = str(item.get("title") or "").strip()
        if not url or url in seen:
            continue
        seen.add(url)
        sources.append(
            {
                "source_id": f"R{len(sources) + 1}",
                "title": title or url,
                "url": url,
                "snippet": str(item.get("snippet") or "").strip(),
                "rank": idx,
            }
        )
    return sources


def build_source_context(sources: list[dict[str, Any]]) -> str:
    return "\n\n".join(
        f"[{source['source_id']}] {source.get('title')}\nURL: {source.get('url')}\nSnippet: {source.get('snippet')}"
        for source in sources
    )


def fallback_answer(query: str, sources: list[dict[str, Any]]) -> str:
    if not sources:
        return "I could not find enough web sources for this research request. Try a more specific query."
    lines = ["I found sources, but the LLM provider was not reachable. Review these results:" ]
    for source in sources[:5]:
        lines.append(f"[{source['source_id']}] {source.get('title')}\n{source.get('url')}\n{source.get('snippet')}")
    return "\n\n".join(lines)


def answer_with_sources(query: str, sources: list[dict[str, Any]]) -> str:
    if not sources:
        return fallback_answer(query, sources)
    messages = [
        {
            "role": "system",
            "content": (
                "You are JARVIS Browser Research. Answer using only the provided web source snippets. "
                "Do not invent facts. If the sources are insufficient, say so. "
                "Cite sources inline using IDs like [R1], [R2]. Answer in the same language as the user."
            ),
        },
        {
            "role": "user",
            "content": f"Research question:\n{query}\n\nSources:\n{build_source_context(sources)}",
        },
    ]
    try:
        return str(call_llm(messages, DEFAULT_MODEL, temperature=0.2, stream=False)).strip()
    except Exception:
        return fallback_answer(query, sources)


def run_research(query: str, limit: int = 6) -> dict[str, Any]:
    q = str(query or "").strip()
    if not q:
        return {"ok": False, "error": "query is required"}
    safe_limit = max(1, min(limit, MAX_RESULTS))
    results = legacy_research.search_web(q, safe_limit)
    sources = normalize_sources(results)
    answer = answer_with_sources(q, sources)
    item = {
        "id": str(uuid.uuid4()),
        "query": q,
        "answer": answer,
        "sources": sources,
        "created_at": now_iso(),
    }
    history = load_history()
    history.insert(0, item)
    save_history(history)
    try:
        audit.log_action(
            "ResearchAsked",
            agent="research",
            tool="research_capture",
            risk_level="low",
            result=q[:160],
            meta={"sources": len(sources), "history_id": item["id"]},
        )
    except Exception:
        pass
    return {"ok": True, "research": item}


def list_research(limit: int = 20) -> dict[str, Any]:
    history = load_history()
    return {"ok": True, "history": history[: max(1, min(limit, 100))], "count": len(history)}


def get_research(research_id: str) -> dict[str, Any]:
    for item in load_history():
        if item.get("id") == research_id:
            return {"ok": True, "research": item}
    return {"ok": False, "error": "research item not found"}


def clear_history() -> dict[str, Any]:
    save_history([])
    try:
        audit.log_action("ResearchHistoryCleared", agent="research", tool="research_capture", risk_level="medium", result="cleared")
    except Exception:
        pass
    return {"ok": True, "history": [], "count": 0}
