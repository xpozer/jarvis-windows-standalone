from __future__ import annotations

from typing import Any

from services.runtime import memory as mem_store
from services.runtime import conversations as conv_store
from services.runtime.audit import audit
from services.runtime.db import connect, init_runtime


def explain_query(query: str, workspace_id: str | None = None) -> dict[str, Any]:
    facts = mem_store.search_facts(query, limit=5, workspace_id=workspace_id)
    convs = conv_store.search_messages(query, limit=5, workspace_id=workspace_id)
    return {
        "query": query,
        "workspace_id": workspace_id,
        "facts": [
            {
                "id": f["id"],
                "text": f["fact_text"],
                "source_type": f.get("source_type", "unknown"),
                "source_ref": f.get("source_ref"),
                "confidence": f.get("confidence", 0.8),
                "workspace_id": f.get("workspace_id", "default"),
                "created_at": f.get("created_at"),
            }
            for f in facts
        ],
        "conversations": [
            {
                "message_id": c["message_id"],
                "session_id": c["session_id"],
                "session_title": c["session_title"],
                "role": c["role"],
                "snippet": c["snippet"],
                "workspace_id": c.get("workspace_id", "default"),
                "time": c["time"],
            }
            for c in convs
        ],
        "total_facts": len(facts),
        "total_conversations": len(convs),
    }


def forget_preview(topic: str, workspace_id: str | None = None) -> dict[str, Any]:
    facts = mem_store.search_facts(topic, limit=20, workspace_id=workspace_id)
    msgs = conv_store.search_messages(topic, limit=20, workspace_id=workspace_id)
    seen_sessions: dict[str, dict[str, Any]] = {}
    for msg in msgs:
        sid = msg["session_id"]
        if sid not in seen_sessions:
            seen_sessions[sid] = {
                "session_id": sid,
                "session_title": msg["session_title"],
                "workspace_id": msg.get("workspace_id", "default"),
                "time": msg["time"],
            }
    return {
        "topic": topic,
        "workspace_id": workspace_id,
        "facts": [
            {
                "id": f["id"],
                "text": f["fact_text"],
                "source_type": f.get("source_type"),
                "workspace_id": f.get("workspace_id", "default"),
                "created_at": f.get("created_at"),
            }
            for f in facts
        ],
        "sessions": list(seen_sessions.values()),
        "fact_count": len(facts),
        "session_count": len(seen_sessions),
        "warning": "Diese Aktion loescht alle gefundenen Fakten und Konversationen. Bestaetigung erforderlich.",
    }


def forget_confirm(fact_ids: list[str], session_ids: list[str]) -> dict[str, Any]:
    deleted_facts = []
    for fid in fact_ids:
        result = mem_store.delete_fact(fid)
        if result.get("ok"):
            deleted_facts.append(fid)

    deleted_sessions = []
    for sid in session_ids:
        if conv_store.delete_session(sid):
            deleted_sessions.append(sid)

    audit(
        "memory_explainability",
        "memory.forget.confirmed",
        f"Vergessen: {len(deleted_facts)} Fakten, {len(deleted_sessions)} Sitzungen",
        "medium",
        {"deleted_facts": deleted_facts, "deleted_sessions": deleted_sessions},
    )
    return {
        "ok": True,
        "deleted_facts": deleted_facts,
        "deleted_sessions": deleted_sessions,
        "total_deleted": len(deleted_facts) + len(deleted_sessions),
    }


def workspace_summary(workspace_id: str | None = None) -> dict[str, Any]:
    init_runtime()
    conv_store.init_conversations()
    with connect() as db:
        if workspace_id:
            sessions_n = db.execute(
                "SELECT COUNT(*) AS n FROM chat_sessions WHERE workspace_id = ?",
                (workspace_id,),
            ).fetchone()["n"]
            messages_n = db.execute(
                "SELECT COUNT(*) AS n FROM chat_messages m JOIN chat_sessions s ON s.id = m.session_id WHERE s.workspace_id = ?",
                (workspace_id,),
            ).fetchone()["n"]
            facts_n = db.execute(
                "SELECT COUNT(*) AS n FROM memory_facts WHERE workspace_id = ?",
                (workspace_id,),
            ).fetchone()["n"]
            return {
                "workspace_id": workspace_id,
                "sessions": int(sessions_n),
                "messages": int(messages_n),
                "facts": int(facts_n),
            }

        ws_data: dict[str, dict[str, Any]] = {}

        for row in db.execute("SELECT workspace_id, COUNT(*) AS n FROM chat_sessions GROUP BY workspace_id").fetchall():
            ws_id = row["workspace_id"] or "default"
            ws_data.setdefault(ws_id, {"workspace_id": ws_id, "sessions": 0, "messages": 0, "facts": 0})
            ws_data[ws_id]["sessions"] = int(row["n"])

        for row in db.execute(
            "SELECT s.workspace_id, COUNT(*) AS n FROM chat_messages m JOIN chat_sessions s ON s.id = m.session_id GROUP BY s.workspace_id"
        ).fetchall():
            ws_id = row["workspace_id"] or "default"
            ws_data.setdefault(ws_id, {"workspace_id": ws_id, "sessions": 0, "messages": 0, "facts": 0})
            ws_data[ws_id]["messages"] = int(row["n"])

        for row in db.execute("SELECT workspace_id, COUNT(*) AS n FROM memory_facts GROUP BY workspace_id").fetchall():
            ws_id = row["workspace_id"] or "default"
            ws_data.setdefault(ws_id, {"workspace_id": ws_id, "sessions": 0, "messages": 0, "facts": 0})
            ws_data[ws_id]["facts"] = int(row["n"])

        summaries = list(ws_data.values())
        total = {
            "sessions": sum(s["sessions"] for s in summaries),
            "messages": sum(s["messages"] for s in summaries),
            "facts": sum(s["facts"] for s in summaries),
        }
        return {"workspaces": summaries, "total": total}
