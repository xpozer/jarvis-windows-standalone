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


def test_w15_error_run_can_retry_and_becomes_running(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)
    client.post(
        "/operator/runs/run_error/event",
        json={"kind": "start", "title": "Start", "workspace_id": "code"},
    )
    client.post(
        "/operator/runs/run_error/event",
        json={"kind": "error", "title": "Fehler", "status": "error", "workspace_id": "code"},
    )

    res = client.post("/operator/runs/run_error/retry", json={"reason": "Noch einmal versuchen"})

    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["run"]["status"] == "running"
    assert data["events"][-1]["kind"] == "retry"


def test_w15_blocked_run_can_resume_after_approval(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)
    client.post(
        "/operator/runs/run_blocked/event",
        json={"kind": "start", "title": "Start", "workspace_id": "code"},
    )
    client.post(
        "/operator/runs/run_blocked/event",
        json={"kind": "approval", "title": "Freigabe", "status": "pending", "workspace_id": "code"},
    )

    res = client.post("/operator/runs/run_blocked/resume", json={"reason": "Freigabe erteilt"})

    assert res.status_code == 200
    data = res.json()
    assert data["run"]["status"] == "running"
    assert data["events"][-1]["kind"] == "retry"
    assert "Resume" in data["events"][-1]["title"]


def test_w15_abort_marks_run_error_and_adds_result(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)
    client.post(
        "/operator/runs/run_abort/event",
        json={"kind": "start", "title": "Start", "workspace_id": "code"},
    )

    res = client.post("/operator/runs/run_abort/abort", json={"reason": "Nutzer stoppt"})

    assert res.status_code == 200
    data = res.json()
    assert data["run"]["status"] == "error"
    assert data["events"][-1]["kind"] == "error"
    assert "Abgebrochen" in data["events"][-1]["title"]


def test_w15_report_summarizes_events(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)
    client.post(
        "/operator/runs/run_report/event",
        json={"kind": "start", "title": "Start", "workspace_id": "code"},
    )
    client.post(
        "/operator/runs/run_report/event",
        json={"kind": "tool", "title": "Diagnose", "status": "ok", "workspace_id": "code"},
    )
    client.post(
        "/operator/runs/run_report/event",
        json={"kind": "result", "title": "Fertig", "status": "done", "workspace_id": "code"},
    )

    res = client.get("/operator/runs/run_report/report")

    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert "Run-ID: run_report" in data["report"]
    assert "Diagnose" in data["report"]


def test_w15_done_run_rejects_recovery(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)
    client.post(
        "/operator/runs/run_done/event",
        json={"kind": "start", "title": "Start", "workspace_id": "code"},
    )
    client.post(
        "/operator/runs/run_done/event",
        json={"kind": "result", "title": "Fertig", "status": "done", "workspace_id": "code"},
    )

    res = client.post("/operator/runs/run_done/retry", json={"reason": "Soll nicht gehen"})

    assert res.status_code == 409
