from __future__ import annotations


def test_proactive_registry_lists_only_whitelisted_triggers(client, monkeypatch, tmp_path):
    from services import proactive_triggers

    monkeypatch.setattr(proactive_triggers, "STATE_FILE", tmp_path / "proactive.json")

    response = client.get("/proactive/triggers")

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    ids = [item["id"] for item in data["triggers"]]
    assert ids == ["reminder_due", "update_ready", "diagnostic_alert", "task_done"]
    assert all(item["enabled"] is True for item in data["triggers"])
    assert data["settings"]["quiet_hours"]["enabled"] is True


def test_proactive_trigger_emits_notification_and_audit(client, monkeypatch, tmp_path):
    import audit_log
    from services import proactive_triggers

    monkeypatch.setattr(proactive_triggers, "STATE_FILE", tmp_path / "proactive.json")
    monkeypatch.setattr(audit_log, "AUDIT_FILE", tmp_path / "audit_log.json")

    response = client.post(
        "/proactive/trigger",
        json={"trigger_id": "reminder_due", "payload": {"title": "Pruefung vorbereiten"}},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["status"] == "emitted"
    assert data["notification"]["trigger_id"] == "reminder_due"
    assert "Pruefung vorbereiten" in data["notification"]["message"]
    audit = client.get("/audit/log", params={"agent": "proactive", "limit": 5}).json()
    assert audit["entries"][0]["action"] == "proactive.trigger.emitted"


def test_proactive_trigger_respects_quiet_hours(client, monkeypatch, tmp_path):
    from services import proactive_triggers

    monkeypatch.setattr(proactive_triggers, "STATE_FILE", tmp_path / "proactive.json")
    monkeypatch.setattr(proactive_triggers, "local_hour", lambda: 23)

    response = client.post(
        "/proactive/trigger",
        json={"trigger_id": "diagnostic_alert", "payload": {"summary": "CPU kritisch"}},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is False
    assert data["status"] == "quiet_hours"
    assert data["notification"] is None


def test_proactive_trigger_rate_limits_per_hour(client, monkeypatch, tmp_path):
    from services import proactive_triggers

    monkeypatch.setattr(proactive_triggers, "STATE_FILE", tmp_path / "proactive.json")
    monkeypatch.setattr(proactive_triggers, "local_hour", lambda: 12)

    first = client.post("/proactive/trigger", json={"trigger_id": "task_done", "payload": {}})
    second = client.post("/proactive/trigger", json={"trigger_id": "task_done", "payload": {}})

    assert first.json()["status"] == "emitted"
    assert second.json()["ok"] is False
    assert second.json()["status"] == "rate_limited"


def test_proactive_unknown_trigger_is_rejected(client, monkeypatch, tmp_path):
    from services import proactive_triggers

    monkeypatch.setattr(proactive_triggers, "STATE_FILE", tmp_path / "proactive.json")

    response = client.post("/proactive/trigger", json={"trigger_id": "send_email_now"})

    assert response.status_code == 400
    assert "nicht freigegeben" in response.json()["detail"]
