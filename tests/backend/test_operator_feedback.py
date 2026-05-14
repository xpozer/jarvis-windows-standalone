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


def test_w13_feedback_includes_last_context_entity(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)

    from services import context_assembly, entities

    entities.upsert_entity(
        entity_type="project", name="Projekt Orion", aliases=["Orion"], workspace_id="code"
    )
    context_assembly.build_bundle("Was ist bei Orion offen?", workspace_id="code")

    res = client.get("/operator/feedback?workspace_id=code")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert any(
        item["kind"] == "entity" and "Projekt Orion" in item["title"] for item in data["items"]
    )


def test_w13_feedback_shows_pending_actions(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)

    from services import usejarvis_runtime

    action = usejarvis_runtime.create_action_request(
        "email.send",
        "Mail an Kunde bestaetigen",
        payload={"workspace_id": "code"},
        risk="high",
    )

    res = client.get("/operator/feedback/latest?workspace_id=code")
    assert res.status_code == 200
    items = res.json()["items"]
    assert any(
        item["kind"] == "approval"
        and item["status"] == "pending"
        and item["source"] == f"action:{action['id']}"
        for item in items
    )


def test_w13_feedback_filters_open_loops_by_workspace(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)

    from services import open_loops

    open_loops.create_open_loop(
        {"title": "Orion Bericht pruefen", "workspace_id": "code", "priority": "high"}
    )
    open_loops.create_open_loop({"title": "Private Rechnung pruefen", "workspace_id": "privat"})

    res = client.get("/operator/feedback?workspace_id=code")
    titles = [item["title"] for item in res.json()["items"]]
    assert "Orion Bericht pruefen" in titles
    assert "Private Rechnung pruefen" not in titles


def test_w13_feedback_maps_audit_errors(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)

    from services.runtime.audit import audit

    audit(
        "tools",
        "tool.run.error",
        "Tool fehlgeschlagen",
        "high",
        {"workspace_id": "code", "tool": "filesystem.write"},
    )

    res = client.get("/operator/feedback?workspace_id=code")
    items = res.json()["items"]
    assert any(
        item["kind"] == "error"
        and item["status"] == "error"
        and item["title"] == "Tool fehlgeschlagen"
        for item in items
    )


def test_w13_feedback_empty_sources_are_stable(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)

    res = client.get("/operator/feedback?workspace_id=code")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert isinstance(data["items"], list)
