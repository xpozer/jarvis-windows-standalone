from __future__ import annotations


def test_b7_first_run_status_creates_default_state(client, monkeypatch, tmp_path):
    from services import first_run

    monkeypatch.setattr(first_run, "FIRST_RUN_FILE", tmp_path / "first_run.json")

    response = client.get("/first-run/status")

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["setup_required"] is True
    assert data["state"]["completed"] is False
    assert data["state"]["privacy"]["mic_default_off"] is True
    assert data["state"]["privacy"]["telemetry"] is False
    assert set(data["next_steps"]) == {
        "provider_choice",
        "microphone_test",
        "workspace_folder",
        "privacy_summary",
    }


def test_b7_first_run_complete_persists_state(client, monkeypatch, tmp_path):
    from services import first_run

    monkeypatch.setattr(first_run, "FIRST_RUN_FILE", tmp_path / "first_run.json")

    response = client.post(
        "/first-run/complete",
        json={
            "mode": "hybrid",
            "provider": "ollama",
            "model": "qwen3:8b",
            "workspace_path": "C:/Users/Test/Documents/JARVIS",
            "steps": {
                "provider_choice": True,
                "microphone_test": True,
                "workspace_folder": True,
                "privacy_summary": True,
            },
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["setup_required"] is False
    assert data["state"]["completed"] is True
    assert data["state"]["mode"] == "hybrid"
    assert data["state"]["provider"] == "ollama"
    assert data["state"]["model"] == "qwen3:8b"
    assert data["state"]["workspace_path"] == "C:/Users/Test/Documents/JARVIS"

    status = client.get("/first-run/status").json()
    assert status["setup_required"] is False
    assert status["next_steps"] == []


def test_b7_first_run_complete_sanitizes_invalid_mode(client, monkeypatch, tmp_path):
    from services import first_run

    monkeypatch.setattr(first_run, "FIRST_RUN_FILE", tmp_path / "first_run.json")

    response = client.post("/first-run/complete", json={"mode": "invalid", "provider": ""})

    assert response.status_code == 200
    data = response.json()
    assert data["state"]["mode"] == "local"
    assert data["state"]["provider"] == "ollama"


def test_b7_first_run_reset(client, monkeypatch, tmp_path):
    from services import first_run

    monkeypatch.setattr(first_run, "FIRST_RUN_FILE", tmp_path / "first_run.json")
    client.post("/first-run/complete", json={"mode": "cloud", "provider": "openai"})

    response = client.post("/first-run/reset")

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["setup_required"] is True
    assert data["state"]["completed"] is False
    assert data["state"]["mode"] == "local"
    assert data["state"]["provider"] == "ollama"


def test_b7_first_run_readiness_defaults_are_safe(client, monkeypatch, tmp_path):
    from services import first_run

    monkeypatch.setattr(first_run, "FIRST_RUN_FILE", tmp_path / "first_run.json")
    monkeypatch.setattr(first_run, "_ollama_reachable", lambda timeout=1.5: False)

    response = client.get("/first-run/readiness")

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["provider"]["provider"] == "ollama"
    assert data["provider"]["ready"] is False
    assert data["provider"]["secret_required"] is False
    assert data["microphone"]["ready"] is True
    assert data["microphone"]["mic_default_off"] is True
    assert data["microphone"]["push_to_talk_required"] is True
    assert data["workspace"]["ready"] is False
    assert data["privacy"]["telemetry"] is False


def test_b7_first_run_readiness_checks_workspace(client, monkeypatch, tmp_path):
    from services import first_run

    workspace = tmp_path / "workspace"
    workspace.mkdir()
    monkeypatch.setattr(first_run, "FIRST_RUN_FILE", tmp_path / "first_run.json")

    response = client.get("/first-run/readiness", params={"workspace_path": str(workspace)})

    assert response.status_code == 200
    data = response.json()
    assert data["workspace"]["ready"] is True
    assert data["workspace"]["exists"] is True
    assert data["workspace"]["is_dir"] is True


def test_b7_first_run_readiness_reports_cloud_provider_secret(client, monkeypatch, tmp_path):
    from services import first_run

    monkeypatch.setattr(first_run, "FIRST_RUN_FILE", tmp_path / "first_run.json")

    response = client.get("/first-run/readiness", params={"provider": "openai"})

    assert response.status_code == 200
    data = response.json()
    assert data["provider"]["provider"] == "openai"
    assert data["provider"]["secret_required"] is True
    assert data["provider"]["secret_env"] == "OPENAI_API_KEY"


def test_b10_wizard_routes_share_first_run_state(client, monkeypatch, tmp_path):
    from services import first_run

    monkeypatch.setattr(first_run, "FIRST_RUN_FILE", tmp_path / "first_run.json")
    monkeypatch.setattr(first_run, "_ollama_reachable", lambda timeout=1.5: False)

    status = client.get("/api/wizard/status")

    assert status.status_code == 200
    data = status.json()
    assert data["ok"] is True
    assert data["current_step"] == "provider_choice"
    assert data["completed"] is False
    assert data["steps"][0]["id"] == "provider_choice"
    assert data["steps"][0]["done"] is False

    advanced = client.post("/api/wizard/advance", json={"step_id": "provider_choice"})
    assert advanced.status_code == 200
    advanced_data = advanced.json()
    assert advanced_data["ok"] is True
    assert advanced_data["steps"][0]["done"] is True
    assert advanced_data["current_step"] == "microphone_test"

    onboarding = client.get("/api/wizard/onboarding")
    assert onboarding.status_code == 200
    onboarding_data = onboarding.json()
    assert onboarding_data["ok"] is True
    assert onboarding_data["wizard"]["current_step"] == "microphone_test"
    assert onboarding_data["readiness"]["provider"]["provider"] == "ollama"

    reset = client.post("/api/wizard/reset")
    assert reset.status_code == 200
    assert reset.json()["current_step"] == "provider_choice"
