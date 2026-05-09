from __future__ import annotations


def test_memory_facts_lists_workspace_scoped_facts(client, monkeypatch, tmp_path):
    from services.runtime import db as runtime_db
    from services.runtime import memory

    monkeypatch.setattr(runtime_db, "DB_PATH", tmp_path / "jarvis_runtime.db")
    memory.add_fact("Projekt Orion nutzt lokale Tests.", workspace_id="code", tags=["projekt"])
    memory.add_fact("Privates Budget liegt nicht im Code Workspace.", workspace_id="privat")

    response = client.get("/memory/facts?workspace_id=code")

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    texts = [item["fact_text"] for item in data["facts"]]
    assert "Projekt Orion nutzt lokale Tests." in texts
    assert "Privates Budget liegt nicht im Code Workspace." not in texts
    assert data["facts"][0]["workspace_id"] == "code"


def test_memory_explain_returns_sources_and_reason(client, monkeypatch, tmp_path):
    from services.runtime import conversations
    from services.runtime import db as runtime_db
    from services.runtime import memory

    monkeypatch.setattr(runtime_db, "DB_PATH", tmp_path / "jarvis_runtime.db")
    monkeypatch.setattr(conversations, "DB_PATH", tmp_path / "jarvis_conversations.db")
    fact = memory.add_fact(
        "Projekt Orion nutzt lokale Tests.",
        source_type="manual",
        source_ref="notiz:1",
        confidence=0.91,
        workspace_id="code",
        tags=["projekt"],
    )
    session_id = conversations.append_turn(
        None,
        "Orion braucht pytest vor dem Merge.",
        "Ich merke mir pytest als Pflicht.",
        agent="general",
        model="qwen3:8b",
        provider="ollama",
        meta={},
        workspace_id="code",
    )

    response = client.get("/memory/explain?q=Orion&workspace_id=code")

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["query"] == "Orion"
    fact_sources = [item for item in data["items"] if item["kind"] == "memory_fact"]
    message_sources = [item for item in data["items"] if item["kind"] == "memory_message"]
    assert fact_sources[0]["id"] == fact["id"]
    assert fact_sources[0]["source_ref"] == "notiz:1"
    assert fact_sources[0]["confidence"] == 0.91
    assert fact_sources[0]["reason"]
    assert message_sources[0]["session_id"] == session_id


def test_memory_forget_preview_and_confirm_delete_matching_items(client, monkeypatch, tmp_path):
    from services.runtime import conversations
    from services.runtime import db as runtime_db
    from services.runtime import memory

    monkeypatch.setattr(runtime_db, "DB_PATH", tmp_path / "jarvis_runtime.db")
    monkeypatch.setattr(conversations, "DB_PATH", tmp_path / "jarvis_conversations.db")
    fact = memory.add_fact("Projekt Orion ist geheim.", workspace_id="code")
    session_id = conversations.append_turn(
        None,
        "Projekt Orion ist geheim.",
        "Verstanden.",
        agent="general",
        model="qwen3:8b",
        provider="ollama",
        meta={},
        workspace_id="code",
    )
    message_id = client.get(f"/memory/session/{session_id}").json()["messages"][0]["id"]

    preview = client.post("/memory/forget/preview", json={"query": "Orion", "workspace_id": "code"})

    assert preview.status_code == 200
    preview_data = preview.json()
    assert preview_data["ok"] is True
    assert preview_data["count"] >= 2
    ids = {item["id"] for item in preview_data["items"]}
    assert fact["id"] in ids
    assert message_id in ids

    confirm = client.post(
        "/memory/forget/confirm",
        json={"query": "Orion", "workspace_id": "code", "item_ids": [fact["id"], message_id]},
    )

    assert confirm.status_code == 200
    data = confirm.json()
    assert data["ok"] is True
    assert data["deleted"]["facts"] == 1
    assert data["deleted"]["messages"] == 1
    assert memory.search_facts("Orion", workspace_id="code") == []
    remaining_texts = [m["text"] for m in client.get(f"/memory/session/{session_id}").json()["messages"]]
    assert "Projekt Orion ist geheim." not in remaining_texts
