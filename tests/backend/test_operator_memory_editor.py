from __future__ import annotations


def test_memory_editor_lists_sessions_with_messages(client, monkeypatch, tmp_path):
    from services.runtime import conversations

    monkeypatch.setattr(conversations, "DB_PATH", tmp_path / "jarvis_runtime.db")
    session_id = conversations.append_turn(
        None,
        "Merke mein Projekt Orion.",
        "Orion wurde im Verlauf gespeichert.",
        agent="general",
        model="qwen3:8b",
        provider="ollama",
        meta={"duration_ms": 12},
    )

    response = client.get("/memory/editor")

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["total_sessions"] == 1
    assert data["total_messages"] == 2
    assert data["sessions"][0]["id"] == session_id
    assert data["sessions"][0]["messages"][0]["id"].startswith("msg_")
    assert data["sessions"][0]["messages"][0]["text"] == "Merke mein Projekt Orion."


def test_memory_editor_can_rename_session(client, monkeypatch, tmp_path):
    from services.runtime import conversations

    monkeypatch.setattr(conversations, "DB_PATH", tmp_path / "jarvis_runtime.db")
    session_id = conversations.append_turn(
        None,
        "Alter Titel",
        "Antwort",
        agent="general",
        model="qwen3:8b",
        provider="ollama",
        meta={},
    )

    response = client.patch(f"/memory/session/{session_id}", json={"title": "Projekt Orion"})

    assert response.status_code == 200
    assert response.json()["session"]["title"] == "Projekt Orion"
    assert client.get(f"/memory/session/{session_id}").json()["title"] == "Projekt Orion"


def test_memory_editor_can_forget_single_message(client, monkeypatch, tmp_path):
    from services.runtime import conversations

    monkeypatch.setattr(conversations, "DB_PATH", tmp_path / "jarvis_runtime.db")
    session_id = conversations.append_turn(
        None,
        "Vergiss diese geheime Zeile.",
        "Antwort bleibt sichtbar.",
        agent="general",
        model="qwen3:8b",
        provider="ollama",
        meta={},
    )
    detail = client.get(f"/memory/session/{session_id}").json()
    message_id = detail["messages"][0]["id"]

    response = client.delete(f"/memory/message/{message_id}")

    assert response.status_code == 200
    assert response.json()["deleted"] == message_id
    texts = [
        item["text"] for item in client.get(f"/memory/session/{session_id}").json()["messages"]
    ]
    assert "Vergiss diese geheime Zeile." not in texts
    assert "Antwort bleibt sichtbar." in texts
