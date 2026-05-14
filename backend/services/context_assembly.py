"""W11 Context Assembly Engine.

Baut vor jeder Antwort/Aktion einen strukturierten Context-Block aus:
- Workspace-Info (W1)
- Memory Facts (lokale Fakten aus memory.search_facts)
- Memory Messages (relevante frühere Gespräche, workspace-gefiltert)

Jedes Item trägt Source, Time, optional Score und Reason. Bundle wird
zu einer einzigen system-Nachricht serialisiert und für Debug gecached.
"""
from __future__ import annotations

from datetime import datetime
from threading import Lock
from typing import Any, Literal, TypedDict

# ── Datenstrukturen ────────────────────────────────────────────────────

ContextKind = Literal["workspace", "entity", "memory_fact", "memory_message", "open_loop", "system_hint"]


class ContextItem(TypedDict, total=False):
    kind: ContextKind
    content: str
    source: str        # z.B. "conversations:chat_abc/msg_123"
    time: str          # ISO8601 oder leer
    score: float       # optional, 0.0-1.0 (Relevanz)
    reason: str        # warum drin? z.B. "keyword match: 'termin'"


class ContextBundle(TypedDict):
    workspace_id: str | None
    workspace_name: str | None
    user_text: str
    items: list[ContextItem]
    token_estimate: int
    prompt_text: str
    truncated: bool
    built_at: str


# ── Konstanten ─────────────────────────────────────────────────────────

DEFAULT_TOKEN_BUDGET = 2000
CHARS_PER_TOKEN = 4

MAX_FACTS = 6
MAX_MESSAGES = 5


# ── Last-Bundle Cache ──────────────────────────────────────────────────

_LAST_LOCK = Lock()
_LAST_BUNDLE: ContextBundle | None = None


def store_last(bundle: ContextBundle) -> None:
    global _LAST_BUNDLE
    with _LAST_LOCK:
        _LAST_BUNDLE = bundle


def get_last() -> ContextBundle | None:
    with _LAST_LOCK:
        return _LAST_BUNDLE


# ── Token-Schätzung ────────────────────────────────────────────────────

def estimate_tokens(text: str) -> int:
    if not text:
        return 0
    return max(1, len(text) // CHARS_PER_TOKEN)


# ── Bundle Builder ─────────────────────────────────────────────────────

def build_bundle(
    user_text: str,
    *,
    workspace_id: str | None = None,
    session_id: str | None = None,
    token_budget: int = DEFAULT_TOKEN_BUDGET,
    max_facts: int = MAX_FACTS,
    max_messages: int = MAX_MESSAGES,
) -> ContextBundle:
    """Build a Context Bundle. Pure function — no LLM calls.

    Sources:
    - Workspace: from conversations.list_workspaces() if workspace_id given
    - Memory facts: from runtime.memory.search_facts()
    - Memory messages: from conversations.search_messages(workspace_id=…)
    """
    items: list[ContextItem] = []
    truncated = False
    user_text_clean = (user_text or "").strip()
    built_at = datetime.now().isoformat(timespec="seconds")

    # User profile (user scope — always injected)
    try:
        from services import user_profile as _up
        profile_str = _up.as_context_string()
        if profile_str:
            items.append(
                {
                    "kind": "system_hint",
                    "content": profile_str,
                    "source": "user_profile",
                    "time": built_at,
                    "score": 1.0,
                    "reason": "Persistentes Nutzerprofil (immer aktiv).",
                }
            )
    except Exception:
        pass

    # Workspace info
    workspace_name: str | None = None
    if workspace_id:
        workspace_name = _resolve_workspace_name(workspace_id)
        if workspace_name:
            items.append(
                {
                    "kind": "workspace",
                    "content": f"Aktueller Workspace: {workspace_name}.",
                    "source": f"workspace:{workspace_id}",
                    "time": built_at,
                    "reason": "Workspace ist aktiv für diesen Chat.",
                }
            )

    # Entity Graph (projects, files, customers, systems)
    if user_text_clean:
        try:
            from services import entities

            for entity in entities.search_entities(user_text_clean, workspace_id=workspace_id, limit=6):
                aliases = ", ".join(str(alias) for alias in entity.get("aliases") or [])
                tags = ", ".join(str(tag) for tag in entity.get("tags") or [])
                details = [f"Typ: {entity.get('entity_type') or 'thing'}"]
                if aliases:
                    details.append(f"Aliases: {aliases}")
                if tags:
                    details.append(f"Tags: {tags}")
                items.append(
                    {
                        "kind": "entity",
                        "content": f"Entitaet {entity.get('canonical_name')} ({'; '.join(details)})",
                        "source": f"memory_entities:{entity.get('id', '?')}",
                        "time": str(entity.get("updated_at") or entity.get("created_at") or ""),
                        "score": float(entity.get("score") or 0.0),
                        "reason": "Entity Graph Treffer auf User-Anfrage.",
                    }
                )
        except Exception:
            pass

    # Memory facts (existing memory.search_facts via memory_context)
    if user_text_clean:
        try:
            from services.runtime.memory import search_facts
            facts = search_facts(user_text_clean, limit=max_facts, workspace_id=workspace_id)
            for fact in facts:
                fact_text = str(fact.get("fact_text") or "").strip()
                if not fact_text:
                    continue
                items.append(
                    {
                        "kind": "memory_fact",
                        "content": fact_text,
                        "source": f"memory_facts:{fact.get('id', '?')}",
                        "time": str(fact.get("created_at") or ""),
                        "score": float(fact.get("score") or 0.0) if fact.get("score") is not None else 0.0,
                        "reason": "Lokaler Fakt mit Treffer auf User-Anfrage.",
                    }
                )
        except Exception:
            pass

    # Memory messages (conversations.search_messages with workspace filter)
    if user_text_clean:
        try:
            from services.runtime import conversations
            hits = conversations.search_messages(user_text_clean, limit=max_messages, workspace_id=workspace_id)
            for hit in hits:
                snippet = str(hit.get("snippet") or hit.get("text") or "").strip()
                if not snippet:
                    continue
                role = str(hit.get("role") or "?")
                title = str(hit.get("session_title") or "?")
                time_str = str(hit.get("time") or "")
                items.append(
                    {
                        "kind": "memory_message",
                        "content": f"[{role} in {title}]: {snippet}",
                        "source": f"conversations:{hit.get('session_id', '?')}/{hit.get('id', '?')}",
                        "time": time_str,
                        "reason": "Früheres Gespräch mit Treffer auf Schlüsselwörter.",
                    }
                )
        except Exception:
            pass

    if _wants_open_loops(user_text_clean):
        try:
            from services import open_loops

            radar = open_loops.radar(workspace_id=workspace_id)
            for item in radar.get("loops", [])[:8]:
                title = str(item.get("title") or "").strip()
                if not title:
                    continue
                parts = [
                    f"Status: {item.get('status') or 'open'}",
                    f"Prioritaet: {item.get('priority') or 'medium'}",
                    f"Quelle: {item.get('source') or item.get('kind') or 'open_loop'}",
                ]
                if item.get("due"):
                    parts.append(f"Faellig: {item.get('due')}")
                items.append(
                    {
                        "kind": "open_loop",
                        "content": f"{title} ({'; '.join(parts)})",
                        "source": str(item.get("id") or "open-loop"),
                        "time": str(item.get("updated_at") or item.get("created_at") or ""),
                        "score": 0.92,
                        "reason": "User fragt nach offenen Punkten.",
                    }
                )
        except Exception:
            pass

    # Token budget enforcement: estimate full text, if over, drop lowest-priority items
    items, prompt_text, token_estimate, was_truncated = _serialize_with_budget(items, token_budget)
    truncated = truncated or was_truncated

    bundle: ContextBundle = {
        "workspace_id": workspace_id,
        "workspace_name": workspace_name,
        "user_text": user_text_clean,
        "items": items,
        "token_estimate": token_estimate,
        "prompt_text": prompt_text,
        "truncated": truncated,
        "built_at": built_at,
    }
    store_last(bundle)
    return bundle


def _resolve_workspace_name(workspace_id: str) -> str | None:
    try:
        from services.runtime import conversations
        for w in conversations.list_workspaces():
            if w.get("id") == workspace_id:
                return str(w.get("name") or workspace_id)
    except Exception:
        pass
    return None


def _serialize_with_budget(
    items: list[ContextItem],
    token_budget: int,
) -> tuple[list[ContextItem], str, int, bool]:
    """Serialize items to a single prompt block. Drop lowest-priority items if over budget.

    Priority: workspace > memory_fact > memory_message. Within same kind, score desc.
    """
    if not items:
        return items, "", 0, False

    # Stable priority sort: workspace first, then facts (by score desc), then messages
    kind_order = {"workspace": 0, "open_loop": 1, "entity": 2, "memory_fact": 3, "memory_message": 4, "system_hint": 5}
    sorted_items = sorted(
        items,
        key=lambda it: (
            kind_order.get(it.get("kind", "system_hint"), 9),
            -float(it.get("score", 0.0) or 0.0),
        ),
    )

    # Build prompt incrementally, drop tail when over budget
    accepted: list[ContextItem] = []
    sections: dict[str, list[str]] = {}
    section_titles = {
        "workspace": "Aktiver Workspace",
        "open_loop": "Offene Schleifen",
        "entity": "Entitaeten",
        "memory_fact": "Lokale Fakten",
        "memory_message": "Relevante frühere Gespräche",
        "system_hint": "Hinweise",
    }
    truncated = False

    for item in sorted_items:
        kind = item.get("kind", "system_hint")
        content = item.get("content", "").strip()
        source = item.get("source", "")
        if not content:
            continue
        line = f"- {content} [Quelle: {source}]" if source else f"- {content}"
        # Tentative serialize and check budget
        candidate_sections = {k: list(v) for k, v in sections.items()}
        candidate_sections.setdefault(kind, []).append(line)
        candidate_text = _join_sections(candidate_sections, section_titles)
        if estimate_tokens(candidate_text) > token_budget and accepted:
            truncated = True
            break
        sections = candidate_sections
        accepted.append(item)

    prompt_text = _join_sections(sections, section_titles)
    if prompt_text:
        prompt_text = (
            "Strukturierter JARVIS Kontextblock (jede Quelle ist überprüfbar; "
            "nutze nur was zur User-Frage passt):\n\n" + prompt_text
        )
    return accepted, prompt_text, estimate_tokens(prompt_text), truncated


def _join_sections(
    sections: dict[str, list[str]],
    titles: dict[str, str],
) -> str:
    out: list[str] = []
    for kind in ["workspace", "open_loop", "entity", "memory_fact", "memory_message", "system_hint"]:
        lines = sections.get(kind)
        if not lines:
            continue
        out.append(f"## {titles.get(kind, kind)}\n" + "\n".join(lines))
    return "\n\n".join(out)


def _wants_open_loops(user_text: str) -> bool:
    text = user_text.casefold()
    markers = ("offen", "zu tun", "todo", "aufgabe", "blockiert", "entscheidung", "erinnerung", "wartet")
    return any(marker in text for marker in markers)


# ── LLM-Integration ────────────────────────────────────────────────────

def to_system_message(bundle: ContextBundle) -> list[dict[str, str]]:
    """Convert bundle to a system-message list (empty if nothing useful)."""
    text = bundle.get("prompt_text", "").strip()
    if not text:
        return []
    return [{"role": "system", "content": text}]


def bundle_summary(bundle: ContextBundle) -> dict[str, Any]:
    """Compact summary for logs/audits/debug UI."""
    counts: dict[str, int] = {}
    for item in bundle.get("items", []):
        k = item.get("kind", "?")
        counts[k] = counts.get(k, 0) + 1
    return {
        "workspace_id": bundle.get("workspace_id"),
        "workspace_name": bundle.get("workspace_name"),
        "token_estimate": bundle.get("token_estimate", 0),
        "truncated": bundle.get("truncated", False),
        "counts": counts,
        "total_items": len(bundle.get("items", [])),
    }
