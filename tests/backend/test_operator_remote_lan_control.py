from __future__ import annotations


def test_remote_status_is_disabled_by_default(client, monkeypatch, tmp_path):
    from services import remote_access

    monkeypatch.setattr(remote_access, "REMOTE_STATE_FILE", tmp_path / "remote_access.json")

    res = client.get("/remote/status")

    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["enabled"] is False
    assert data["token_configured"] is False
    assert "token" not in data


def test_remote_enable_returns_token_once_and_stores_only_hash(client, monkeypatch, tmp_path):
    from services import remote_access

    state_file = tmp_path / "remote_access.json"
    monkeypatch.setattr(remote_access, "REMOTE_STATE_FILE", state_file)

    res = client.post("/remote/enable", json={"label": "Telefon", "ttl_minutes": 15})

    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["enabled"] is True
    assert data["token"]
    assert data["token_configured"] is True
    raw = state_file.read_text(encoding="utf-8")
    assert data["token"] not in raw
    assert "token_hash" in raw

    status = client.get("/remote/status").json()
    assert "token" not in status
    assert status["enabled"] is True
    assert status["label"] == "Telefon"


def test_remote_ping_requires_valid_token(client, monkeypatch, tmp_path):
    from services import remote_access

    monkeypatch.setattr(remote_access, "REMOTE_STATE_FILE", tmp_path / "remote_access.json")
    token = client.post("/remote/enable", json={"label": "Tablet"}).json()["token"]

    assert client.get("/remote/ping").status_code == 401
    assert (
        client.get("/remote/ping", headers={"X-JARVIS-REMOTE-TOKEN": "falsch"}).status_code == 403
    )

    ok = client.get("/remote/ping", headers={"X-JARVIS-REMOTE-TOKEN": token})
    assert ok.status_code == 200
    data = ok.json()
    assert data["ok"] is True
    assert data["remote"] == "authorized"


def test_remote_disable_revokes_token(client, monkeypatch, tmp_path):
    from services import remote_access

    monkeypatch.setattr(remote_access, "REMOTE_STATE_FILE", tmp_path / "remote_access.json")
    token = client.post("/remote/enable", json={"label": "Tablet"}).json()["token"]

    disabled = client.post("/remote/disable")

    assert disabled.status_code == 200
    assert disabled.json()["enabled"] is False
    assert (
        client.get("/remote/ping", headers={"Authorization": f"Bearer {token}"}).status_code == 403
    )
