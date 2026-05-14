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


def test_w16_template_can_be_created_and_listed(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)

    created = client.post(
        "/operator/templates",
        json={
            "name": "Systemdiagnose",
            "description": "Kurzer lokaler Check",
            "workspace_id": "code",
            "steps": [
                {"tool": "diagnostics.run_check", "title": "Diagnose", "args": {"scope": "basic"}}
            ],
        },
    )

    assert created.status_code == 200
    template = created.json()["template"]
    assert template["name"] == "Systemdiagnose"
    assert template["version"] == 1

    listed = client.get("/operator/templates?workspace_id=code")
    assert listed.status_code == 200
    assert [item["id"] for item in listed.json()["templates"]] == [template["id"]]


def test_w16_patch_increments_template_version(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)
    template_id = client.post(
        "/operator/templates",
        json={"name": "Diag", "workspace_id": "code", "steps": [{"tool": "diagnostics.run_check"}]},
    ).json()["template"]["id"]

    patched = client.patch(f"/operator/templates/{template_id}", json={"description": "Neu"})

    assert patched.status_code == 200
    assert patched.json()["template"]["version"] == 2
    assert patched.json()["template"]["description"] == "Neu"


def test_w16_disabled_template_cannot_run(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)
    template_id = client.post(
        "/operator/templates",
        json={
            "name": "Diag",
            "workspace_id": "code",
            "enabled": False,
            "steps": [{"tool": "diagnostics.run_check"}],
        },
    ).json()["template"]["id"]

    res = client.post(f"/operator/templates/{template_id}/run")

    assert res.status_code == 409


def test_w16_template_run_creates_plan_and_timeline(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)
    template_id = client.post(
        "/operator/templates",
        json={
            "name": "Diag",
            "workspace_id": "code",
            "steps": [{"tool": "diagnostics.run_check", "title": "Diagnose"}],
        },
    ).json()["template"]["id"]

    run = client.post(f"/operator/templates/{template_id}/run").json()

    assert run["ok"] is True
    assert run["plan"]["status"] == "done"
    detail = client.get(f"/operator/runs/{run['run_id']}").json()
    assert detail["run"]["workspace_id"] == "code"
    assert any(event["kind"] == "tool" for event in detail["events"])


def test_w16_high_risk_template_blocks_for_approval(monkeypatch, tmp_path):
    client = _client_with_temp_store(monkeypatch, tmp_path)
    template_id = client.post(
        "/operator/templates",
        json={
            "name": "Datei schreiben",
            "workspace_id": "code",
            "steps": [
                {
                    "tool": "filesystem.write_text",
                    "title": "Schreiben",
                    "args": {"path": "x.txt", "content": "hi"},
                }
            ],
        },
    ).json()["template"]["id"]

    run = client.post(f"/operator/templates/{template_id}/run").json()

    assert run["ok"] is False
    assert run["plan"]["status"] == "blocked"
    detail = client.get(f"/operator/runs/{run['run_id']}").json()
    assert detail["run"]["status"] == "blocked"
    assert any(event["kind"] == "approval" for event in detail["events"])
