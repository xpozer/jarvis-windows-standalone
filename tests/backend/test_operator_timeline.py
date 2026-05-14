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


def test_w14_run_can_be_created_with_start_event(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)

    res = client.post(
        "/operator/runs/run_alpha/event",
        json={"kind": "start", "title": "Diagnose starten", "workspace_id": "code"},
    )

    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["run"]["id"] == "run_alpha"
    assert data["run"]["status"] == "running"
    assert data["event"]["kind"] == "start"


def test_w14_events_are_chronological_per_run(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)

    client.post(
        "/operator/runs/run_alpha/event",
        json={"kind": "start", "title": "Start", "workspace_id": "code"},
    )
    client.post(
        "/operator/runs/run_alpha/event",
        json={"kind": "tool", "title": "Tool", "status": "ok", "workspace_id": "code"},
    )
    client.post(
        "/operator/runs/run_alpha/event",
        json={"kind": "result", "title": "Fertig", "status": "ok", "workspace_id": "code"},
    )

    res = client.get("/operator/runs/run_alpha")
    data = res.json()
    assert [event["kind"] for event in data["events"]] == ["start", "tool", "result"]
    assert data["run"]["status"] == "done"


def test_w14_runs_are_filtered_by_workspace(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)

    client.post(
        "/operator/runs/run_code/event",
        json={"kind": "start", "title": "Code", "workspace_id": "code"},
    )
    client.post(
        "/operator/runs/run_privat/event",
        json={"kind": "start", "title": "Privat", "workspace_id": "privat"},
    )

    res = client.get("/operator/runs?workspace_id=code")
    ids = [run["id"] for run in res.json()["runs"]]
    assert ids == ["run_code"]


def test_w14_pending_approval_can_be_linked_as_event(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)

    from services import usejarvis_runtime

    action = usejarvis_runtime.create_action_request(
        "filesystem.write_text",
        "Datei schreiben",
        payload={"workspace_id": "code"},
        risk="high",
    )

    res = client.post(
        "/operator/runs/run_alpha/event",
        json={
            "kind": "approval",
            "title": "Freigabe wartet",
            "status": "pending",
            "source": f"action:{action['id']}",
            "workspace_id": "code",
        },
    )

    assert res.status_code == 200
    detail = client.get("/operator/runs/run_alpha").json()
    assert detail["run"]["status"] == "blocked"
    assert detail["events"][-1]["source"] == f"action:{action['id']}"


def test_w14_error_event_marks_run_error(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)

    client.post(
        "/operator/runs/run_alpha/event",
        json={"kind": "start", "title": "Start", "workspace_id": "code"},
    )
    client.post(
        "/operator/runs/run_alpha/event",
        json={
            "kind": "error",
            "title": "Tool fehlgeschlagen",
            "status": "error",
            "workspace_id": "code",
        },
    )

    detail = client.get("/operator/runs/run_alpha").json()
    assert detail["run"]["status"] == "error"
    assert detail["events"][-1]["kind"] == "error"


def test_w14_plan_run_writes_timeline(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)

    res = client.post(
        "/plans/run",
        json={
            "plan_id": "plan_alpha",
            "goal": "Diagnose lesen",
            "workspace_id": "code",
            "steps": [
                {
                    "tool": "diagnostics.run_check",
                    "title": "Systemdiagnose",
                    "args": {"scope": "basic"},
                }
            ],
        },
    )
    assert res.status_code == 200

    detail = client.get("/operator/runs/plan_alpha").json()
    kinds = [event["kind"] for event in detail["events"]]
    assert "start" in kinds
    assert "tool" in kinds
    assert detail["run"]["workspace_id"] == "code"


def test_w14_plan_blocked_tool_writes_approval_event(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)

    res = client.post(
        "/plans/run",
        json={
            "plan_id": "plan_blocked",
            "goal": "Datei schreiben",
            "workspace_id": "code",
            "steps": [
                {
                    "tool": "filesystem.write_text",
                    "title": "Datei schreiben",
                    "args": {"path": "x.txt", "content": "hi"},
                }
            ],
        },
    )
    assert res.status_code == 200

    detail = client.get("/operator/runs/plan_blocked").json()
    assert detail["run"]["status"] == "blocked"
    assert any(
        event["kind"] == "approval" and event["status"] == "pending" for event in detail["events"]
    )
