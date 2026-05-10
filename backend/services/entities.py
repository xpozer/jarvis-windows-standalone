from __future__ import annotations

import json
import re
import uuid
from typing import Any

from config import FILE_INDEX_FILE
from services.runtime import conversations, memory
from services.runtime.db import connect, init_runtime, now_iso, row_to_dict
from utils import read_json


ENTITY_LIMIT = 80


def init_entities() -> None:
    init_runtime()


def upsert_entity(
    *,
    entity_type: str,
    name: str,
    aliases: list[str] | None = None,
    tags: list[str] | None = None,
    workspace_id: str | None = None,
    source_type: str = "manual",
    source_ref: str | None = None,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    init_entities()
    canonical = _clean_name(name)
    if not canonical:
        raise ValueError("Entity-Name fehlt.")
    etype = _clean_token(entity_type or "thing")
    ws = _workspace(workspace_id)
    ts = now_iso()
    next_aliases = _unique([*(aliases or []), _short_alias(canonical)])
    next_tags = _unique(tags or [])
    next_metadata = metadata.copy() if isinstance(metadata, dict) else {}
    if source_type or source_ref:
        _merge_source(next_metadata, source_type or "manual", source_ref or canonical)

    with connect() as db:
        row = db.execute(
            """
            SELECT * FROM memory_entities
            WHERE workspace_id = ? AND entity_type = ? AND lower(canonical_name) = lower(?)
            LIMIT 1
            """,
            (ws, etype, canonical),
        ).fetchone()
        if row:
            item = row_to_dict(row)
            merged_aliases = _unique([*(item.get("aliases") or []), *next_aliases])
            merged_tags = _unique([*(item.get("tags") or []), *next_tags])
            merged_metadata = _merge_metadata(item.get("metadata") or {}, next_metadata)
            db.execute(
                """
                UPDATE memory_entities
                   SET aliases_json = ?, tags_json = ?, metadata_json = ?,
                       source_type = ?, source_ref = ?, updated_at = ?
                 WHERE id = ?
                """,
                (
                    json.dumps(merged_aliases, ensure_ascii=False),
                    json.dumps(merged_tags, ensure_ascii=False),
                    json.dumps(merged_metadata, ensure_ascii=False),
                    source_type or item.get("source_type") or "manual",
                    source_ref or item.get("source_ref"),
                    ts,
                    item["id"],
                ),
            )
            return get_entity(str(item["id"])) or item

        entity_id = f"ent_{uuid.uuid4().hex}"
        db.execute(
            """
            INSERT INTO memory_entities(
                id, entity_type, canonical_name, aliases_json, tags_json, metadata_json,
                workspace_id, source_type, source_ref, created_at, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                entity_id,
                etype,
                canonical,
                json.dumps(next_aliases, ensure_ascii=False),
                json.dumps(next_tags, ensure_ascii=False),
                json.dumps(next_metadata, ensure_ascii=False),
                ws,
                source_type or "manual",
                source_ref,
                ts,
                ts,
            ),
        )
    return get_entity(entity_id) or {}


def get_entity(entity_id: str) -> dict[str, Any] | None:
    init_entities()
    with connect() as db:
        row = db.execute("SELECT * FROM memory_entities WHERE id = ?", (entity_id,)).fetchone()
    return row_to_dict(row) if row else None


def update_entity(entity_id: str, body: dict[str, Any]) -> dict[str, Any] | None:
    init_entities()
    current = get_entity(entity_id)
    if not current:
        return None
    canonical = _clean_name(str(body.get("name") or body.get("canonical_name") or current["canonical_name"]))
    aliases = _unique(body.get("aliases") if isinstance(body.get("aliases"), list) else current.get("aliases") or [])
    tags = _unique(body.get("tags") if isinstance(body.get("tags"), list) else current.get("tags") or [])
    etype = _clean_token(str(body.get("entity_type") or current["entity_type"]))
    metadata = current.get("metadata") if isinstance(current.get("metadata"), dict) else {}
    with connect() as db:
        db.execute(
            """
            UPDATE memory_entities
               SET entity_type = ?, canonical_name = ?, aliases_json = ?, tags_json = ?,
                   metadata_json = ?, updated_at = ?
             WHERE id = ?
            """,
            (
                etype,
                canonical,
                json.dumps(aliases, ensure_ascii=False),
                json.dumps(tags, ensure_ascii=False),
                json.dumps(metadata, ensure_ascii=False),
                now_iso(),
                entity_id,
            ),
        )
    return get_entity(entity_id)


def search_entities(
    q: str = "",
    *,
    workspace_id: str | None = None,
    limit: int = 20,
    entity_type: str | None = None,
) -> list[dict[str, Any]]:
    init_entities()
    query = (q or "").strip().casefold()
    terms = _terms(query)
    ws = (workspace_id or "").strip()
    max_items = max(1, min(int(limit or 20), ENTITY_LIMIT))
    sql = "SELECT * FROM memory_entities"
    params: list[Any] = []
    filters: list[str] = []
    if ws:
        filters.append("workspace_id = ?")
        params.append(ws)
    if entity_type:
        filters.append("entity_type = ?")
        params.append(_clean_token(entity_type))
    if filters:
        sql += " WHERE " + " AND ".join(filters)
    sql += " ORDER BY updated_at DESC LIMIT 500"
    with connect() as db:
        rows = db.execute(sql, params).fetchall()

    scored: list[tuple[int, dict[str, Any]]] = []
    for row in rows:
        item = row_to_dict(row)
        haystack = " ".join(
            [
                str(item.get("canonical_name") or ""),
                str(item.get("entity_type") or ""),
                " ".join(str(alias) for alias in item.get("aliases") or []),
                " ".join(str(tag) for tag in item.get("tags") or []),
                json.dumps(item.get("metadata") or {}, ensure_ascii=False),
            ]
        ).casefold()
        score = 1 if not terms else 0
        if query and query in haystack:
            score += 8
        score += sum(2 for term in terms if term in haystack)
        if score > 0:
            item["score"] = score
            scored.append((score, item))
    scored.sort(key=lambda pair: (pair[0], pair[1].get("updated_at") or ""), reverse=True)
    return [item for _, item in scored[:max_items]]


def rebuild_entities(workspace_id: str | None = None) -> dict[str, Any]:
    init_entities()
    created: dict[str, dict[str, Any]] = {}
    ws = (workspace_id or "").strip() or None

    for session in conversations.list_sessions_with_messages(limit=80, messages_per_session=20, workspace_id=ws):
        sid = str(session.get("id") or "")
        for message in session.get("messages") or []:
            text = str(message.get("text") or "")
            for candidate in extract_candidates(text):
                entity = upsert_entity(
                    entity_type=candidate["entity_type"],
                    name=candidate["name"],
                    aliases=candidate["aliases"],
                    tags=["auto", "conversation"],
                    workspace_id=session.get("workspace_id") or ws,
                    source_type="conversation",
                    source_ref=f"{sid}/{message.get('id')}",
                    metadata={"sources": [{"type": "conversation", "ref": f"{sid}/{message.get('id')}"}]},
                )
                created[entity["id"]] = entity

    try:
        from services import open_loops

        for loop in open_loops.radar(workspace_id=ws).get("loops", []):
            for candidate in extract_candidates(str(loop.get("title") or "")):
                entity = upsert_entity(
                    entity_type=candidate["entity_type"],
                    name=candidate["name"],
                    aliases=candidate["aliases"],
                    tags=["auto", "open_loop"],
                    workspace_id=loop.get("workspace_id") or ws,
                    source_type="open_loop",
                    source_ref=str(loop.get("id") or ""),
                    metadata={"sources": [{"type": "open_loop", "ref": str(loop.get("id") or "")}]},
                )
                created[entity["id"]] = entity
    except Exception:
        pass

    for item in _file_items():
        path = str(item.get("path") or item.get("stored_path") or item.get("filename") or item.get("name") or "")
        name = str(item.get("name") or item.get("filename") or path.rsplit("/", 1)[-1] or "").strip()
        if not name:
            continue
        file_ws = str(item.get("workspace_id") or ws or "default")
        if ws and file_ws != ws:
            continue
        entity = upsert_entity(
            entity_type="file",
            name=name[:160],
            aliases=[path] if path and path != name else [],
            tags=["auto", "file"],
            workspace_id=file_ws,
            source_type="file_index",
            source_ref=path or name,
            metadata={"sources": [{"type": "file", "ref": path or name}]},
        )
        created[entity["id"]] = entity

    return {"ok": True, "count": len(created), "entities": list(created.values())}


def forget_preview(q: str, workspace_id: str | None = None, limit: int = 30) -> dict[str, Any]:
    query = (q or "").strip()
    if not query:
        return {"ok": True, "count": 0, "items": []}
    max_items = max(1, min(int(limit or 30), 80))
    items: list[dict[str, Any]] = []

    for entity in search_entities(query, workspace_id=workspace_id, limit=max_items):
        items.append(
            {
                "kind": "entity",
                "id": entity["id"],
                "text": entity["canonical_name"],
                "workspace_id": entity.get("workspace_id"),
                "source_type": entity.get("source_type"),
                "source_ref": entity.get("source_ref"),
                "reason": "Entitaet passt zum Vergessen-Suchbegriff.",
            }
        )
    for fact in memory.search_facts(query, limit=max_items, workspace_id=workspace_id):
        items.append(
            {
                "kind": "memory_fact",
                "id": fact["id"],
                "text": fact.get("fact_text"),
                "fact_text": fact.get("fact_text"),
                "workspace_id": fact.get("workspace_id"),
                "source_type": fact.get("source_type"),
                "source_ref": fact.get("source_ref"),
                "reason": "Fakt passt zum Vergessen-Suchbegriff.",
            }
        )
    for hit in conversations.search_messages(query, limit=max_items, workspace_id=workspace_id):
        items.append(
            {
                "kind": "memory_message",
                "id": hit.get("message_id"),
                "text": hit.get("snippet"),
                "source_ref": hit.get("session_id"),
                "reason": "Gespeicherte Nachricht passt zum Vergessen-Suchbegriff.",
            }
        )
    try:
        from services import open_loops

        needle = query.casefold()
        for loop in open_loops.radar(workspace_id=workspace_id).get("loops", []):
            title = str(loop.get("title") or "")
            if needle in title.casefold():
                items.append(
                    {
                        "kind": "open_loop",
                        "id": loop.get("id"),
                        "text": title,
                        "workspace_id": loop.get("workspace_id"),
                        "source_type": loop.get("source"),
                        "reason": "Offene Schleife passt zum Vergessen-Suchbegriff.",
                    }
                )
    except Exception:
        pass

    return {"ok": True, "count": len(items[:max_items]), "items": items[:max_items]}


def extract_candidates(text: str) -> list[dict[str, Any]]:
    clean = " ".join(str(text or "").split())
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    patterns = [
        ("project", r"\bProjekt\s+([A-ZÄÖÜ][\wÄÖÜäöüß-]{2,})"),
        ("customer", r"\bKunde\s+([A-ZÄÖÜ][\wÄÖÜäöüß-]{2,})"),
        ("system", r"\bSystem\s+([A-ZÄÖÜ][\wÄÖÜäöüß-]{2,})"),
    ]
    for entity_type, pattern in patterns:
        for match in re.finditer(pattern, clean):
            alias = match.group(1).strip(".,:;!?()[]{}")
            name = f"{match.group(0).split()[0]} {alias}"
            key = f"{entity_type}:{name.casefold()}"
            if key in seen:
                continue
            seen.add(key)
            out.append({"entity_type": entity_type, "name": name, "aliases": [alias]})
    return out


def _file_items() -> list[dict[str, Any]]:
    try:
        data = read_json(FILE_INDEX_FILE, [])
        return data if isinstance(data, list) else []
    except Exception:
        return []


def _merge_metadata(left: dict[str, Any], right: dict[str, Any]) -> dict[str, Any]:
    merged = dict(left)
    for key, value in right.items():
        if key == "sources":
            for source in value if isinstance(value, list) else []:
                _merge_source(merged, str(source.get("type") or "unknown"), str(source.get("ref") or ""))
        else:
            merged[key] = value
    return merged


def _merge_source(metadata: dict[str, Any], source_type: str, source_ref: str) -> None:
    sources = metadata.get("sources")
    if not isinstance(sources, list):
        sources = []
    source = {"type": source_type, "ref": source_ref}
    if source not in sources:
        sources.append(source)
    metadata["sources"] = sources[-40:]


def _clean_name(value: str) -> str:
    return " ".join(str(value or "").strip().split())[:180]


def _clean_token(value: str) -> str:
    return re.sub(r"[^a-z0-9_-]+", "_", str(value or "thing").strip().lower())[:40] or "thing"


def _workspace(value: str | None) -> str:
    return (value or "default").strip() or "default"


def _short_alias(canonical: str) -> str:
    parts = canonical.split(maxsplit=1)
    return parts[1] if len(parts) == 2 and parts[0].lower() in {"projekt", "kunde", "system"} else canonical


def _unique(values: list[Any]) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for value in values:
        clean = _clean_name(str(value))
        key = clean.casefold()
        if clean and key not in seen:
            out.append(clean)
            seen.add(key)
    return out


def _terms(query: str) -> list[str]:
    return [term for term in re.findall(r"[\wÄÖÜäöüß-]{2,}", query.casefold())[:10]]
