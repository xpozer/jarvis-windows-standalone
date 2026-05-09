from __future__ import annotations


def test_plan_run_executes_readonly_steps_in_order(client, tmp_path):
    work = tmp_path / "work"
    work.mkdir()
    note = work / "note.txt"
    note.write_text("Hallo Plan", encoding="utf-8")

    response = client.post(
        "/plans/run",
        json={
            "goal": "Lokale Datei pruefen",
            "steps": [
                {
                    "title": "Ordner lesen",
                    "tool": "filesystem.list_dir",
                    "args": {"path": str(work), "limit": 5},
                },
                {
                    "title": "Datei lesen",
                    "tool": "filesystem.read_text",
                    "args": {"path": str(note)},
                },
            ],
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["status"] == "done"
    assert [step["status"] for step in data["steps"]] == ["done", "done"]
    assert data["steps"][0]["result"]["result"]["count"] >= 1
    assert data["steps"][1]["result"]["result"]["content"] == "Hallo Plan"


def test_plan_run_blocks_on_approval_step(client, tmp_path):
    target = tmp_path / "freigabe.txt"

    response = client.post(
        "/plans/run",
        json={
            "goal": "Text vorbereiten",
            "steps": [
                {
                    "title": "Datei schreiben vorbereiten",
                    "tool": "filesystem.write_text",
                    "args": {"path": str(target), "content": "braucht Freigabe"},
                },
                {
                    "title": "Danach lesen",
                    "tool": "filesystem.read_text",
                    "args": {"path": str(target)},
                },
            ],
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is False
    assert data["status"] == "blocked"
    assert data["steps"][0]["status"] == "blocked"
    assert data["steps"][0]["approval_required"] is True
    assert data["steps"][1]["status"] == "pending"
    assert target.exists() is False


def test_plan_run_stops_on_step_error(client):
    response = client.post(
        "/plans/run",
        json={
            "goal": "Fehler sichtbar machen",
            "steps": [
                {"title": "Unbekanntes Tool", "tool": "filesystem.unknown", "args": {}},
                {"title": "Nicht mehr ausfuehren", "tool": "diagnostics.run_check", "args": {}},
            ],
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is False
    assert data["status"] == "error"
    assert data["steps"][0]["status"] == "error"
    assert data["steps"][1]["status"] == "pending"
    assert "nicht freigegeben" in data["steps"][0]["error"]


def test_plan_run_enforces_max_steps(client):
    response = client.post(
        "/plans/run",
        json={
            "goal": "Zu viele Schritte",
            "steps": [
                {"title": f"Step {index}", "tool": "diagnostics.run_check", "args": {}}
                for index in range(12)
            ],
        },
    )

    assert response.status_code == 400
    assert "maximal" in response.json()["detail"]


def test_chat_stream_emits_plan_step_events(client, monkeypatch, tmp_path):
    from routes import local_chat
    from services.runtime import conversations

    monkeypatch.setattr(conversations, "DB_PATH", tmp_path / "jarvis_runtime.db")
    monkeypatch.setattr(
        local_chat, "call_llm", lambda messages, model, temperature, stream=False: iter(["ok"])
    )
    monkeypatch.setattr(
        local_chat.usejarvis_runtime, "memory_context", lambda user_text, limit=6: []
    )
    monkeypatch.setattr(
        local_chat.usejarvis_runtime, "extract_facts_from_text", lambda text, source_ref="": []
    )
    monkeypatch.setattr(local_chat.usejarvis_runtime, "audit", lambda *args, **kwargs: None)

    response = client.post("/api/chat/stream", json={"message": "Pruefe das System"})

    assert response.status_code == 200
    body = response.text
    assert "event: plan_step" in body
    assert "Plan erstellt" in body
    assert "Antwort vorbereiten" in body
