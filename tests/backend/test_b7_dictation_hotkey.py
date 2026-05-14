from __future__ import annotations


def patch_hotkey_file(monkeypatch, tmp_path):
    from services import dictation_hotkey

    monkeypatch.setattr(
        dictation_hotkey, "HOTKEY_STATE_FILE", tmp_path / "dictation_hotkey_state.json"
    )
    return dictation_hotkey


def test_b7_hotkey_status_defaults_are_safe(client, monkeypatch, tmp_path):
    patch_hotkey_file(monkeypatch, tmp_path)

    response = client.get("/dictation/hotkey-runner/status")

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    state = data["state"]
    assert state["enabled"] is False
    assert state["registered"] is False
    assert state["runner_active"] is False
    assert state["mode"] == "prototype_signal_only"
    assert state["safety"]["direct_insert_enabled"] is False
    assert state["safety"]["approval_required_for_insert"] is True


def test_b7_hotkey_configure_from_dictation_hotkey_route(client, monkeypatch, tmp_path):
    patch_hotkey_file(monkeypatch, tmp_path)

    response = client.post("/dictation/hotkey", json={"enabled": True, "combo": "Ctrl+Shift+D"})

    assert response.status_code == 200
    state = response.json()["state"]
    assert state["enabled"] is True
    assert state["combo"] == "Ctrl+Shift+D"
    assert state["registered"] is False


def test_b7_hotkey_runner_start_and_stop(client, monkeypatch, tmp_path):
    patch_hotkey_file(monkeypatch, tmp_path)

    started = client.post("/dictation/hotkey-runner/start")
    assert started.status_code == 200
    assert started.json()["state"]["runner_active"] is True
    assert started.json()["state"]["registered"] is False

    stopped = client.post("/dictation/hotkey-runner/stop")
    assert stopped.status_code == 200
    assert stopped.json()["state"]["runner_active"] is False


def test_b7_hotkey_signal_requires_active_runner(client, monkeypatch, tmp_path):
    patch_hotkey_file(monkeypatch, tmp_path)

    response = client.post("/dictation/hotkey-runner/signal", json={"source": "test"})

    assert response.status_code == 409
    assert response.json()["detail"]["error"] == "hotkey runner is not active"


def test_b7_hotkey_signal_starts_dictation_session(client, monkeypatch, tmp_path):
    patch_hotkey_file(monkeypatch, tmp_path)
    client.post("/dictation/hotkey-runner/start")

    response = client.post("/dictation/hotkey-runner/signal", json={"source": "test"})

    assert response.status_code == 200
    data = response.json()
    assert data["event"]["type"] == "hotkey_pressed"
    assert data["state"]["runner_active"] is True

    status = client.get("/dictation/status").json()
    assert status["state"]["active"] is True
    assert status["hotkey_runner"]["last_event"]["type"] == "hotkey_pressed"
