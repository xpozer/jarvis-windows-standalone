from __future__ import annotations


def test_o5_registry_exposes_write_tools_as_high_risk(client):
    response = client.get("/tools/registry")

    assert response.status_code == 200
    tools = response.json()["tools"]
    write_tool = next(item for item in tools if item.get("id") == "filesystem.write_text")
    email_tool = next(item for item in tools if item.get("id") == "email.create_draft")
    calendar_tool = next(item for item in tools if item.get("id") == "calendar.create_draft")

    assert write_tool["risk"] == "high"
    assert write_tool["requires_approval"] is True
    assert email_tool["requires_approval"] is True
    assert calendar_tool["requires_approval"] is True


def test_o5_write_text_requires_confirmation_then_executes(client, monkeypatch, tmp_path):
    from services.runtime import db

    monkeypatch.setattr(db, "DB_PATH", tmp_path / "jarvis_runtime.db")
    target = tmp_path / "o5-write.txt"

    prepared = client.post(
        "/tools/run",
        json={
            "tool": "filesystem.write_text",
            "args": {"path": str(target), "content": "freigegeben", "overwrite": True},
            "reason": "Testdatei erzeugen",
        },
    )

    assert prepared.status_code == 200
    payload = prepared.json()
    assert payload["ok"] is True
    assert payload["requires_confirmation"] is True
    assert payload["approval_required"] is True
    action = payload["action"]
    assert action["status"] == "pending_approval"
    assert action["action_type"] == "filesystem.write_text_file"
    assert not target.exists()

    confirmed = client.post("/actions/confirm", json={"action_id": action["id"]})

    assert confirmed.status_code == 200
    data = confirmed.json()
    assert data["ok"] is True
    assert data["executed"] is True
    assert data["result"]["ok"] is True
    assert target.read_text(encoding="utf-8") == "freigegeben"


def test_o5_reject_write_text_does_not_execute(client, monkeypatch, tmp_path):
    from services.runtime import db

    monkeypatch.setattr(db, "DB_PATH", tmp_path / "jarvis_runtime.db")
    target = tmp_path / "o5-reject.txt"

    prepared = client.post(
        "/tools/run",
        json={"tool": "filesystem.write_text", "args": {"path": str(target), "content": "nope"}},
    ).json()

    cancelled = client.post("/actions/cancel", json={"action_id": prepared["action"]["id"]})

    assert cancelled.status_code == 200
    assert cancelled.json()["ok"] is True
    assert cancelled.json()["status"] == "rejected"
    assert not target.exists()


def test_o5_create_draft_tools_confirm_without_external_side_effects(client, monkeypatch, tmp_path):
    from services.runtime import db

    monkeypatch.setattr(db, "DB_PATH", tmp_path / "jarvis_runtime.db")

    email = client.post(
        "/tools/run",
        json={
            "tool": "email.create_draft",
            "args": {"to": "kunde@example.com", "subject": "Status", "body": "Hallo"},
        },
    ).json()
    calendar = client.post(
        "/tools/run",
        json={
            "tool": "calendar.create_draft",
            "args": {
                "title": "Pruefung",
                "start": "2026-05-09T10:00:00",
                "end": "2026-05-09T11:00:00",
            },
        },
    ).json()

    email_confirmed = client.post("/actions/confirm", json={"action_id": email["action"]["id"]})
    calendar_confirmed = client.post(
        "/actions/confirm", json={"action_id": calendar["action"]["id"]}
    )

    assert email_confirmed.status_code == 200
    assert email_confirmed.json()["result"]["draft"]["to"] == "kunde@example.com"
    assert email_confirmed.json()["result"]["sent"] is False
    assert calendar_confirmed.status_code == 200
    assert calendar_confirmed.json()["result"]["draft"]["title"] == "Pruefung"
    assert calendar_confirmed.json()["result"]["created"] is False
