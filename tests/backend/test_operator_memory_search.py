from __future__ import annotations


def test_memory_search_finds_persisted_conversation_hits(client, monkeypatch, tmp_path):
    from services.runtime import conversations

    monkeypatch.setattr(conversations, "DB_PATH", tmp_path / "jarvis_runtime.db")
    session_id = conversations.append_turn(
        None,
        "Wir planen das Projekt Hydra fuer die Werkstatt.",
        "Hydra wurde als Werkstatt-Projekt notiert.",
        agent="general",
        model="qwen3:8b",
        provider="ollama",
        meta={"duration_ms": 10},
    )

    response = client.get("/memory/search", params={"q": "Hydra Werkstatt", "limit": 5})

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["query"] == "Hydra Werkstatt"
    assert data["mode"] == "keyword"
    assert data["total"] >= 1
    assert data["results"][0]["session_id"] == session_id
    assert "Hydra" in data["results"][0]["snippet"]
    assert data["results"][0]["source"] == "conversation"


def test_memory_search_requires_query(client, monkeypatch, tmp_path):
    from services.runtime import conversations

    monkeypatch.setattr(conversations, "DB_PATH", tmp_path / "jarvis_runtime.db")

    response = client.get("/memory/search", params={"q": "   "})

    assert response.status_code == 400
    assert "Suchbegriff fehlt" in response.json()["detail"]


def test_chat_injects_conversation_search_hits_into_prompt(client, monkeypatch, tmp_path):
    from routes import local_chat
    from services.runtime import conversations

    seen_messages: list[list[dict[str, str]]] = []

    def fake_llm(messages, model, temperature, stream=False):
        seen_messages.append(messages)
        return "Antwort"

    monkeypatch.setattr(conversations, "DB_PATH", tmp_path / "jarvis_runtime.db")
    monkeypatch.setattr(local_chat, "call_llm", fake_llm)
    monkeypatch.setattr(
        local_chat.usejarvis_runtime, "memory_context", lambda user_text, limit=6: []
    )
    monkeypatch.setattr(
        local_chat.usejarvis_runtime, "extract_facts_from_text", lambda text, source_ref="": []
    )
    monkeypatch.setattr(local_chat.usejarvis_runtime, "audit", lambda *args, **kwargs: None)

    client.post("/api/chat", json={"message": "Projekt Hydra braucht eine VDE-Pruefung."})
    client.post("/api/chat", json={"message": "Was weisst du noch ueber Hydra?"})

    prompt = "\n".join(item["content"] for item in seen_messages[-1])
    assert "Relevante" in prompt and "Gespr" in prompt
    assert "Projekt Hydra braucht eine VDE-Pruefung" in prompt
