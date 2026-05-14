from __future__ import annotations

from fastapi.testclient import TestClient


def _client_with_temp_store(monkeypatch, tmp_path):
    from services import open_loops
    from services.runtime import conversations
    from services.runtime import db as runtime_db

    db_path = tmp_path / "jarvis_runtime.db"
    monkeypatch.setattr(runtime_db, "DB_PATH", db_path)
    monkeypatch.setattr(conversations, "DB_PATH", db_path)
    monkeypatch.setattr(open_loops, "OPEN_LOOPS_FILE", tmp_path / "open_loops.json")

    from main import app  # type: ignore

    return TestClient(app)


def test_w12_entity_create_search_and_tags(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)

    created = client.post(
        "/entities",
        json={
            "entity_type": "project",
            "name": "Projekt Orion",
            "aliases": ["Orion"],
            "tags": ["kunde", "angebot"],
            "workspace_id": "code",
            "source_type": "manual",
            "source_ref": "memory-editor",
        },
    )

    assert created.status_code == 200
    entity = created.json()["entity"]
    assert entity["canonical_name"] == "Projekt Orion"
    assert entity["workspace_id"] == "code"
    assert "Orion" in entity["aliases"]
    assert "angebot" in entity["tags"]

    found = client.get("/entities/search?q=Orion&workspace_id=code")
    assert found.status_code == 200
    names = [item["canonical_name"] for item in found.json()["entities"]]
    assert "Projekt Orion" in names


def test_w12_rebuild_links_open_loops_and_conversations(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)

    from services import open_loops
    from services.runtime import conversations

    sid = conversations.ensure_session(
        "chat_orion", "Projekt Orion braucht Angebot", workspace_id="code"
    )
    conversations.append_message(sid, "operator", "Projekt Orion braucht ein neues Angebot.")
    open_loops.create_open_loop({"title": "Projekt Orion Angebot klaeren", "workspace_id": "code"})

    rebuilt = client.post("/entities/rebuild", json={"workspace_id": "code"})
    assert rebuilt.status_code == 200
    data = rebuilt.json()
    assert data["ok"] is True
    assert data["count"] >= 1

    found = client.get("/entities/search?q=Orion&workspace_id=code").json()
    entity = next(item for item in found["entities"] if item["canonical_name"] == "Projekt Orion")
    sources = entity["metadata"].get("sources", [])
    assert any(source["type"] == "conversation" for source in sources)
    assert any(source["type"] == "open_loop" for source in sources)


def test_w12_forget_preview_lists_affected_sources(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)

    from services import open_loops
    from services.runtime import conversations, memory

    client.post(
        "/entities",
        json={
            "entity_type": "project",
            "name": "Projekt Orion",
            "aliases": ["Orion"],
            "workspace_id": "code",
        },
    )
    memory.add_fact("Projekt Orion nutzt lokale Freigaben.", workspace_id="code")
    sid = conversations.ensure_session("chat_orion", "Orion Verlauf", workspace_id="code")
    conversations.append_message(sid, "operator", "Orion muss im Bericht stehen.")
    open_loops.create_open_loop({"title": "Orion Bericht pruefen", "workspace_id": "code"})

    preview = client.get("/entities/forget-preview?q=Orion&workspace_id=code")
    assert preview.status_code == 200
    data = preview.json()
    assert data["ok"] is True
    assert data["count"] >= 4
    kinds = {item["kind"] for item in data["items"]}
    assert {"entity", "memory_fact", "memory_message", "open_loop"} <= kinds


def test_w12_context_bundle_includes_entities(monkeypatch, tmp_path):
    _client_with_temp_store(monkeypatch, tmp_path)

    from services import context_assembly, entities

    entities.upsert_entity(
        entity_type="project",
        name="Projekt Orion",
        aliases=["Orion"],
        tags=["angebot"],
        workspace_id="code",
    )

    bundle = context_assembly.build_bundle("Was ist bei Orion offen?", workspace_id="code")
    entity_items = [item for item in bundle["items"] if item.get("kind") == "entity"]

    assert entity_items
    assert "Projekt Orion" in entity_items[0]["content"]
    assert "Entitaet" in bundle["prompt_text"]
