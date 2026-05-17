"""Knowledge Graph API — /api/knowledge/*"""
from __future__ import annotations

import asyncio
import os
import re
from datetime import datetime
from pathlib import Path
from typing import AsyncGenerator

from fastapi import APIRouter, File, UploadFile
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import shutil

from config import BASE_DIR, ANTHROPIC_API_KEY

router = APIRouter(prefix="/api/knowledge", tags=["knowledge-graph"])

WIKI_DIR = BASE_DIR / "wiki"
RAW_DIR = BASE_DIR / "backend" / "knowledge" / "raw"
GRAPH_EVENTS_FILE = BASE_DIR / "backend" / "knowledge" / "output" / "graph-events.jsonl"
MODEL = "claude-sonnet-4-6"
CLUSTERS = ["sap-fsm", "vde-dguv", "im-lernen", "projekte", "persoenlich"]
CLUSTER_DISPLAY = {
    "sap-fsm": "SAP PM / FSM",
    "vde-dguv": "VDE / DGUV",
    "im-lernen": "Industriemeister Lernen",
    "projekte": "Projekte",
    "persoenlich": "Persönlich",
}
CLUSTER_KEYWORDS = {
    "sap-fsm": ["sap", "fsm", "pm", "auftrag", "wartung", "work order", "dispatch"],
    "vde-dguv": ["vde", "dguv", "norm", "trbs", "elektro", "electric", "voltage"],
    "im-lernen": ["industriemeister", "meister", "prüfung", "exam", "formel", "lernen", "bwha", "mikp"],
    "projekte": ["jarvis", "projekt", "bayer", "tectrion", "e41", "ladesäule"],
    "persoenlich": ["persönlich", "workflow", "alltag", "präferenz", "daily", "routine"],
}


# ── Graph scanner ──────────────────────────────────────────────────────────

def _scan_wiki() -> dict:
    nodes: dict[str, dict] = {}
    raw_edges: list[tuple[str, str]] = []

    if not WIKI_DIR.exists():
        return {"nodes": [], "edges": []}

    for md_file in sorted(WIKI_DIR.rglob("*.md")):
        if md_file.name.startswith("_"):
            continue
        rel = md_file.relative_to(WIKI_DIR)
        cluster = rel.parts[0] if len(rel.parts) > 1 else "uncategorized"
        slug = md_file.stem
        content = md_file.read_text(encoding="utf-8", errors="replace")
        title_m = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
        label = title_m.group(1).strip() if title_m else slug.replace("-", " ").title()
        last_modified = datetime.fromtimestamp(md_file.stat().st_mtime).isoformat()
        if slug not in nodes:
            nodes[slug] = {"id": slug, "label": label, "cluster": cluster, "incoming": 0, "lastUpdated": last_modified}
        for link in re.findall(r"\[\[([^\]]+)\]\]", content):
            raw_edges.append((slug, link.strip().lower().replace(" ", "-")))

    for _src, tgt in raw_edges:
        if tgt in nodes:
            nodes[tgt]["incoming"] += 1

    edge_weights: dict[tuple[str, str], int] = {}
    for src, tgt in raw_edges:
        edge_weights[(src, tgt)] = edge_weights.get((src, tgt), 0) + 1

    return {
        "nodes": [
            {"id": n["id"], "label": n["label"], "cluster": n["cluster"],
             "size": max(1, n["incoming"]), "lastUpdated": n["lastUpdated"]}
            for n in nodes.values()
        ],
        "edges": [
            {"source": s, "target": t, "weight": w}
            for (s, t), w in edge_weights.items()
        ],
    }


# ── GET /graph ─────────────────────────────────────────────────────────────

@router.get("/graph")
def get_graph():
    return _scan_wiki()


# ── GET /graph/events (SSE) ────────────────────────────────────────────────

async def _sse_events() -> AsyncGenerator[str, None]:
    GRAPH_EVENTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not GRAPH_EVENTS_FILE.exists():
        GRAPH_EVENTS_FILE.touch()
    last_pos = GRAPH_EVENTS_FILE.stat().st_size
    ping_ticks = 0
    while True:
        await asyncio.sleep(1)
        ping_ticks += 1
        size = GRAPH_EVENTS_FILE.stat().st_size
        if size > last_pos:
            with GRAPH_EVENTS_FILE.open("r", encoding="utf-8") as f:
                f.seek(last_pos)
                new = f.read()
            last_pos = size
            for line in new.splitlines():
                line = line.strip()
                if line:
                    yield f"data: {line}\n\n"
        if ping_ticks >= 15:
            yield ": ping\n\n"
            ping_ticks = 0


@router.get("/graph/events")
async def get_graph_events():
    return StreamingResponse(
        _sse_events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


# ── GET /stats ─────────────────────────────────────────────────────────────

@router.get("/stats")
def get_stats():
    data = _scan_wiki()
    nodes = data["nodes"]
    cluster_counts: dict[str, int] = {}
    for node in nodes:
        c = node["cluster"]
        cluster_counts[c] = cluster_counts.get(c, 0) + 1
    dates = [n["lastUpdated"] for n in nodes if n.get("lastUpdated")]
    return {
        "totalNodes": len(nodes),
        "totalEdges": len(data["edges"]),
        "clusters": [{"name": k, "nodeCount": v} for k, v in sorted(cluster_counts.items())],
        "lastUpdated": max(dates) if dates else None,
    }


# ── POST /query ────────────────────────────────────────────────────────────

class QueryRequest(BaseModel):
    question: str


async def _stream_answer(question: str) -> AsyncGenerator[str, None]:
    master = WIKI_DIR / "_master-index.md"
    context_parts = [f"## Wiki Master Index\n{master.read_text(encoding='utf-8')}" if master.exists() else ""]

    q_lower = question.lower()
    relevant = [c for c, kws in CLUSTER_KEYWORDS.items() if any(kw in q_lower for kw in kws)]
    if not relevant:
        relevant = CLUSTERS

    for cluster in relevant:
        cluster_dir = WIKI_DIR / cluster
        if not cluster_dir.exists():
            continue
        index = cluster_dir / "_index.md"
        if index.exists():
            context_parts.append(f"## {CLUSTER_DISPLAY.get(cluster, cluster)}\n{index.read_text(encoding='utf-8')}")
        articles = sorted(
            [f for f in cluster_dir.glob("*.md") if f.name != "_index.md"],
            key=lambda f: f.stat().st_mtime,
            reverse=True,
        )[:3]
        for art in articles:
            context_parts.append(f"### {art.stem}\n{art.read_text(encoding='utf-8', errors='replace')[:2000]}")

    context = "\n\n---\n\n".join(context_parts)
    api_key = ANTHROPIC_API_KEY or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        yield "Error: ANTHROPIC_API_KEY not configured."
        return

    import anthropic
    client = anthropic.Anthropic(api_key=api_key)
    with client.messages.stream(
        model=MODEL,
        max_tokens=2048,
        system=(
            "You are the JARVIS knowledge librarian. Answer using only the provided wiki context. "
            "Be concise and factual. Use bullets where helpful. If context is insufficient, say so."
        ),
        messages=[{"role": "user", "content": f"Wiki context:\n\n{context}\n\n---\n\nQuestion: {question}"}],
    ) as stream:
        for text in stream.text_stream:
            yield text


@router.post("/query")
async def knowledge_query(body: QueryRequest):
    return StreamingResponse(_stream_answer(body.question), media_type="text/plain")


# ── GET /article/{label} ───────────────────────────────────────────────────

@router.get("/article/{label}")
def get_article(label: str):
    if not WIKI_DIR.exists():
        return {"label": label, "cluster": "unknown", "content": "", "linkedNodes": []}
    slug = label.lower().replace(" ", "-")
    for md_file in WIKI_DIR.rglob("*.md"):
        if md_file.name.startswith("_"):
            continue
        if md_file.stem.lower() == slug or md_file.stem == label:
            rel = md_file.relative_to(WIKI_DIR)
            cluster = rel.parts[0] if len(rel.parts) > 1 else "uncategorized"
            content = md_file.read_text(encoding="utf-8", errors="replace")
            links = re.findall(r"\[\[([^\]]+)\]\]", content)
            return {"label": label, "cluster": cluster, "content": content, "linkedNodes": links}
    return {
        "label": label,
        "cluster": "unknown",
        "content": f"# {label}\n\nKein Artikel gefunden.",
        "linkedNodes": [],
    }


# ── POST /upload ────────────────────────────────────────────────────────────

@router.post("/upload")
async def upload_knowledge(file: UploadFile = File(...)):
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    filename = file.filename or "upload"
    dest = RAW_DIR / filename
    with dest.open("wb") as f:
        shutil.copyfileobj(file.file, f)
    return {"status": "queued", "filename": filename}
