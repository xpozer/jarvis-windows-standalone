"""W2 Runbook Runner — API Tests."""

from __future__ import annotations

SAMPLE_STEPS = [
    {"tool": "filesystem.list_dir", "args": {"path": "."}, "title": "Verzeichnis lesen"},
]


def test_create_runbook(client, monkeypatch, tmp_path):
    from services.runtime import runbooks

    monkeypatch.setattr(runbooks, "DB_PATH", tmp_path / "jarvis_runtime.db")

    res = client.post(
        "/runbooks", json={"title": "Test Runbook", "goal": "Alles prüfen", "steps": SAMPLE_STEPS}
    )
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert "id" in data["runbook"]


def test_list_runbooks(client, monkeypatch, tmp_path):
    from services.runtime import runbooks

    monkeypatch.setattr(runbooks, "DB_PATH", tmp_path / "jarvis_runtime.db")

    client.post("/runbooks", json={"title": "List Runbook", "goal": "Liste testen", "steps": []})
    res = client.get("/runbooks")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert isinstance(data["runbooks"], list)
    assert any(rb["title"] == "List Runbook" for rb in data["runbooks"])


def test_get_runbook(client, monkeypatch, tmp_path):
    from services.runtime import runbooks

    monkeypatch.setattr(runbooks, "DB_PATH", tmp_path / "jarvis_runtime.db")

    create_res = client.post(
        "/runbooks", json={"title": "Get Runbook", "goal": "Abrufen testen", "steps": []}
    )
    rb_id = create_res.json()["runbook"]["id"]

    res = client.get(f"/runbooks/{rb_id}")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["runbook"]["id"] == rb_id


def test_delete_runbook(client, monkeypatch, tmp_path):
    from services.runtime import runbooks

    monkeypatch.setattr(runbooks, "DB_PATH", tmp_path / "jarvis_runtime.db")

    create_res = client.post(
        "/runbooks", json={"title": "Delete Runbook", "goal": "Loeschen testen", "steps": []}
    )
    rb_id = create_res.json()["runbook"]["id"]

    del_res = client.delete(f"/runbooks/{rb_id}")
    assert del_res.status_code == 200
    assert del_res.json()["ok"] is True

    get_res = client.get(f"/runbooks/{rb_id}")
    assert get_res.status_code == 404


def test_start_run(client, monkeypatch, tmp_path):
    from services import tool_engine
    from services.runtime import runbooks

    monkeypatch.setattr(runbooks, "DB_PATH", tmp_path / "jarvis_runtime.db")
    monkeypatch.setattr(
        tool_engine, "run", lambda body: {"ok": True, "tool_id": body.get("tool", "")}
    )

    create_res = client.post(
        "/runbooks", json={"title": "Run Runbook", "goal": "Run starten", "steps": SAMPLE_STEPS}
    )
    rb_id = create_res.json()["runbook"]["id"]

    res = client.post(f"/runbooks/{rb_id}/run")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert "id" in data["run"]
    assert "status" in data["run"]


def test_list_runs(client, monkeypatch, tmp_path):
    from services import tool_engine
    from services.runtime import runbooks

    monkeypatch.setattr(runbooks, "DB_PATH", tmp_path / "jarvis_runtime.db")
    monkeypatch.setattr(
        tool_engine, "run", lambda body: {"ok": True, "tool_id": body.get("tool", "")}
    )

    create_res = client.post(
        "/runbooks", json={"title": "Runs Runbook", "goal": "Runs auflisten", "steps": SAMPLE_STEPS}
    )
    rb_id = create_res.json()["runbook"]["id"]
    client.post(f"/runbooks/{rb_id}/run")

    res = client.get(f"/runbooks/{rb_id}/runs")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert isinstance(data["runs"], list)
    assert len(data["runs"]) >= 1


def test_get_run(client, monkeypatch, tmp_path):
    from services import tool_engine
    from services.runtime import runbooks

    monkeypatch.setattr(runbooks, "DB_PATH", tmp_path / "jarvis_runtime.db")
    monkeypatch.setattr(
        tool_engine, "run", lambda body: {"ok": True, "tool_id": body.get("tool", "")}
    )

    create_res = client.post(
        "/runbooks", json={"title": "GetRun Runbook", "goal": "Run abrufen", "steps": SAMPLE_STEPS}
    )
    rb_id = create_res.json()["runbook"]["id"]
    run_res = client.post(f"/runbooks/{rb_id}/run")
    run_id = run_res.json()["run"]["id"]

    res = client.get(f"/runbooks/runs/{run_id}")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["run"]["id"] == run_id


def test_abort_run(client, monkeypatch, tmp_path):
    from services import tool_engine
    from services.runtime import runbooks

    monkeypatch.setattr(runbooks, "DB_PATH", tmp_path / "jarvis_runtime.db")
    # Blockiere das Tool damit der Run im blocked-Status bleibt
    monkeypatch.setattr(
        tool_engine,
        "run",
        lambda body: {
            "ok": True,
            "tool_id": body.get("tool", ""),
            "requires_approval": True,
            "action": {},
        },
    )

    create_res = client.post(
        "/runbooks",
        json={"title": "Abort Runbook", "goal": "Abbrechen testen", "steps": SAMPLE_STEPS},
    )
    rb_id = create_res.json()["runbook"]["id"]
    run_res = client.post(f"/runbooks/{rb_id}/run")
    run_id = run_res.json()["run"]["id"]

    res = client.post(f"/runbooks/runs/{run_id}/abort")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["run"]["status"] == "aborted"


def test_export_report(client, monkeypatch, tmp_path):
    from services import tool_engine
    from services.runtime import runbooks

    monkeypatch.setattr(runbooks, "DB_PATH", tmp_path / "jarvis_runtime.db")
    monkeypatch.setattr(
        tool_engine, "run", lambda body: {"ok": True, "tool_id": body.get("tool", "")}
    )

    create_res = client.post(
        "/runbooks",
        json={"title": "Report Runbook", "goal": "Bericht exportieren", "steps": SAMPLE_STEPS},
    )
    rb_id = create_res.json()["runbook"]["id"]
    run_res = client.post(f"/runbooks/{rb_id}/run")
    run_id = run_res.json()["run"]["id"]

    res = client.get(f"/runbooks/runs/{run_id}/report")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert isinstance(data["report"], str)
    assert "Runbook-Bericht" in data["report"]


def test_unknown_runbook_404(client, monkeypatch, tmp_path):
    from services.runtime import runbooks

    monkeypatch.setattr(runbooks, "DB_PATH", tmp_path / "jarvis_runtime.db")

    res = client.get("/runbooks/nope")
    assert res.status_code == 404
