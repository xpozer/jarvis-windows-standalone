from __future__ import annotations


def test_memory_sessions_api_persists_chat_turns(client, monkeypatch, tmp_path):
    from routes import local_chat
    from services.runtime import conversations

    monkeypatch.setattr(conversations, "DB_PATH", tmp_path / "jarvis_runtime.db")
    monkeypatch.setattr(
        local_chat,
        "call_llm",
        lambda messages, model, temperature, stream=False: "Gespeicherte Antwort",
    )
    monkeypatch.setattr(
        local_chat.usejarvis_runtime, "memory_context", lambda user_text, limit=6: []
    )
    monkeypatch.setattr(
        local_chat.usejarvis_runtime, "extract_facts_from_text", lambda text, source_ref="": []
    )
    monkeypatch.setattr(local_chat.usejarvis_runtime, "audit", lambda *args, **kwargs: None)

    created = client.post("/api/chat", json={"message": "Merke dieses Gespraech"}).json()

    sessions = client.get("/memory/sessions")
    assert sessions.status_code == 200
    assert sessions.json()["sessions"][0]["id"] == created["session_id"]
    assert sessions.json()["sessions"][0]["message_count"] == 2

    detail = client.get(f"/memory/session/{created['session_id']}")
    assert detail.status_code == 200
    assert [item["role"] for item in detail.json()["messages"]] == ["operator", "jarvis"]
    assert detail.json()["messages"][0]["text"] == "Merke dieses Gespraech"
    assert detail.json()["messages"][1]["text"] == "Gespeicherte Antwort"


def test_chat_reuses_persisted_session_history_when_request_history_is_empty(
    client, monkeypatch, tmp_path
):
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

    first = client.post("/api/chat", json={"message": "Mein Projekt heisst Alpha"}).json()
    client.post(
        "/api/chat",
        json={"message": "Wie heisst mein Projekt?", "session_id": first["session_id"]},
    )

    second_prompt = "\n".join(item["content"] for item in seen_messages[-1])
    assert "Mein Projekt heisst Alpha" in second_prompt
    assert "Antwort" in second_prompt


def test_memory_session_delete_removes_persisted_conversation(client, monkeypatch, tmp_path):
    from routes import local_chat
    from services.runtime import conversations

    monkeypatch.setattr(conversations, "DB_PATH", tmp_path / "jarvis_runtime.db")
    monkeypatch.setattr(
        local_chat, "call_llm", lambda messages, model, temperature, stream=False: "ok"
    )
    monkeypatch.setattr(
        local_chat.usejarvis_runtime, "memory_context", lambda user_text, limit=6: []
    )
    monkeypatch.setattr(
        local_chat.usejarvis_runtime, "extract_facts_from_text", lambda text, source_ref="": []
    )
    monkeypatch.setattr(local_chat.usejarvis_runtime, "audit", lambda *args, **kwargs: None)

    session_id = client.post("/api/chat", json={"message": "delete me"}).json()["session_id"]

    deleted = client.delete(f"/memory/session/{session_id}")

    assert deleted.status_code == 200
    assert deleted.json() == {"ok": True, "deleted": session_id}
    assert client.get("/memory/sessions").json()["sessions"] == []
    assert client.get(f"/memory/session/{session_id}").status_code == 404
