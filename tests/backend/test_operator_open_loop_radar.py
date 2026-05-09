from __future__ import annotations


def test_w9_open_loops_starts_empty(client, monkeypatch, tmp_path):
    from services import open_loops

    monkeypatch.setattr(open_loops, "OPEN_LOOPS_FILE", tmp_path / "open_loops.json")

    response = client.get("/open-loops")

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["count"] == 0
    assert data["loops"] == []
    assert data["summary"]["open"] == 0


def test_w9_create_and_filter_open_loop_by_workspace(client, monkeypatch, tmp_path):
    from services import open_loops

    monkeypatch.setattr(open_loops, "OPEN_LOOPS_FILE", tmp_path / "open_loops.json")

    created = client.post(
        "/open-loops",
        json={
            "title": "Kunde Mueller Rueckmeldung",
            "source": "manual",
            "priority": "high",
            "due": "2026-05-10",
            "workspace_id": "work-a",
        },
    )

    assert created.status_code == 200
    item = created.json()
    assert item["title"] == "Kunde Mueller Rueckmeldung"
    assert item["status"] == "open"
    assert item["priority"] == "high"

    same_workspace = client.get("/open-loops?workspace_id=work-a").json()
    other_workspace = client.get("/open-loops?workspace_id=work-b").json()

    assert same_workspace["count"] == 1
    assert other_workspace["count"] == 0


def test_w9_patch_open_loop_status_due_priority_source(client, monkeypatch, tmp_path):
    from services import open_loops

    monkeypatch.setattr(open_loops, "OPEN_LOOPS_FILE", tmp_path / "open_loops.json")
    loop_id = client.post("/open-loops", json={"title": "Entscheidung offen"}).json()["id"]

    patched = client.patch(
        f"/open-loops/{loop_id}",
        json={"status": "waiting", "due": "2026-05-11", "priority": "medium", "source": "chat"},
    )

    assert patched.status_code == 200
    data = patched.json()
    assert data["status"] == "waiting"
    assert data["due"] == "2026-05-11"
    assert data["priority"] == "medium"
    assert data["source"] == "chat"


def test_w9_radar_includes_tasks_reminders_and_pending_actions(client, monkeypatch, tmp_path):
    from services import open_loops
    from services.runtime import db
    from config import TASKS_FILE, REMINDERS_FILE
    import services._runtime as core

    monkeypatch.setattr(open_loops, "OPEN_LOOPS_FILE", tmp_path / "open_loops.json")
    monkeypatch.setattr(core, "TASKS_FILE", tmp_path / "tasks.json")
    monkeypatch.setattr(core, "REMINDERS_FILE", tmp_path / "reminders.json")
    monkeypatch.setattr(db, "DB_PATH", tmp_path / "jarvis_runtime.db")

    client.post("/tasks", json={"text": "Angebot pruefen", "due": "2026-05-10"})
    client.post("/reminders", json={"text": "Rueckruf", "when": "2026-05-10T10:00"})
    client.post(
        "/actions/prepare",
        json={"action_type": "manual.confirm", "summary": "Freigabe wartet", "risk": "high"},
    )

    radar = client.get("/open-loops/radar").json()
    kinds = {item["kind"] for item in radar["loops"]}

    assert radar["ok"] is True
    assert {"task", "reminder", "action"} <= kinds
    assert radar["summary"]["open"] >= 3


def test_w9_context_bundle_includes_open_loops_for_open_questions(monkeypatch, tmp_path):
    from services import context_assembly, open_loops

    monkeypatch.setattr(open_loops, "OPEN_LOOPS_FILE", tmp_path / "open_loops.json")
    open_loops.create_open_loop({"title": "Entscheidung Angebot", "workspace_id": "work-a"})

    bundle = context_assembly.build_bundle("Was ist noch offen?", workspace_id="work-a")

    assert any(item.get("kind") == "open_loop" for item in bundle["items"])
    assert "Entscheidung Angebot" in bundle["prompt_text"]
