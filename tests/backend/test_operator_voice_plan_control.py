from __future__ import annotations

SAMPLE_STEPS = [
    {"tool": "filesystem.list_dir", "args": {"path": "."}, "title": "Verzeichnis pruefen"},
]


def test_voice_command_starts_matching_runbook(client, monkeypatch, tmp_path):
    from services import tool_engine
    from services.runtime import runbooks

    monkeypatch.setattr(runbooks, "DB_PATH", tmp_path / "jarvis_runtime.db")
    monkeypatch.setattr(tool_engine, "run", lambda body: {"ok": True, "tool_id": body["tool"]})
    runbook = runbooks.save_runbook(
        "Morgencheck", "System pruefen", SAMPLE_STEPS, workspace_id="code"
    )

    res = client.post(
        "/voice/runbook/command",
        json={"text": "Jarvis starte Runbook Morgencheck", "workspace_id": "code"},
    )

    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["handled"] is True
    assert data["intent"] == "start"
    assert data["runbook"]["id"] == runbook["id"]
    assert data["run"]["status"] == "done"
    assert "gestartet" in data["spoken"]


def test_voice_command_reports_latest_run_status(client, monkeypatch, tmp_path):
    from services import tool_engine
    from services.runtime import runbooks

    monkeypatch.setattr(runbooks, "DB_PATH", tmp_path / "jarvis_runtime.db")
    monkeypatch.setattr(tool_engine, "run", lambda body: {"ok": True, "tool_id": body["tool"]})
    runbook = runbooks.save_runbook(
        "Diagnose", "Diagnose pruefen", SAMPLE_STEPS, workspace_id="code"
    )
    client.post(f"/runbooks/{runbook['id']}/run?workspace_id=code")

    res = client.post(
        "/voice/runbook/command",
        json={"text": "Wie ist der Runbook Status?", "workspace_id": "code"},
    )

    assert res.status_code == 200
    data = res.json()
    assert data["handled"] is True
    assert data["intent"] == "status"
    assert data["run"]["runbook_id"] == runbook["id"]
    assert "Status" in data["spoken"]


def test_voice_command_can_abort_latest_blocked_run(client, monkeypatch, tmp_path):
    from services import tool_engine
    from services.runtime import runbooks

    monkeypatch.setattr(runbooks, "DB_PATH", tmp_path / "jarvis_runtime.db")
    monkeypatch.setattr(
        tool_engine,
        "run",
        lambda body: {"ok": True, "tool_id": body["tool"], "requires_approval": True, "action": {}},
    )
    runbook = runbooks.save_runbook(
        "Freigabecheck", "Freigabe pruefen", SAMPLE_STEPS, workspace_id="code"
    )
    run = client.post(f"/runbooks/{runbook['id']}/run?workspace_id=code").json()["run"]
    assert run["status"] == "blocked"

    res = client.post(
        "/voice/runbook/command",
        json={"text": "Jarvis pausiere das Runbook", "workspace_id": "code"},
    )

    assert res.status_code == 200
    data = res.json()
    assert data["handled"] is True
    assert data["intent"] == "abort"
    assert data["run"]["status"] == "aborted"
    assert data["run"]["id"] == run["id"]


def test_voice_command_ignores_non_runbook_text(client, monkeypatch, tmp_path):
    from services.runtime import runbooks

    monkeypatch.setattr(runbooks, "DB_PATH", tmp_path / "jarvis_runtime.db")

    res = client.post(
        "/voice/runbook/command",
        json={"text": "Hallo Jarvis wie geht es dir?", "workspace_id": "code"},
    )

    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["handled"] is False
