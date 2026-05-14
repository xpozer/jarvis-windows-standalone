"""W8 Desktop Control - kontrollierte Click/Type Aktionen."""

from __future__ import annotations


def test_w8_registry_exposes_desktop_control_as_high_risk(client):
    response = client.get("/tools/registry")

    assert response.status_code == 200
    tools = response.json()["tools"]
    click_tool = next(item for item in tools if item.get("id") == "desktop.click")
    type_tool = next(item for item in tools if item.get("id") == "desktop.type_text")

    assert click_tool["risk"] == "high"
    assert click_tool["requires_approval"] is True
    assert type_tool["risk"] == "high"
    assert type_tool["requires_approval"] is True


def test_w8_desktop_click_requires_confirmation_then_executes(client, monkeypatch, tmp_path):
    from services import desktop_control
    from services.runtime import db

    monkeypatch.setattr(db, "DB_PATH", tmp_path / "jarvis_runtime.db")
    calls: list[dict] = []

    def fake_click(x: int, y: int, button: str = "left") -> dict:
        calls.append({"x": x, "y": y, "button": button})
        return {"ok": True, "action": "desktop.click", "x": x, "y": y, "button": button}

    monkeypatch.setattr(desktop_control, "click", fake_click)

    prepared = client.post(
        "/tools/run",
        json={
            "tool": "desktop.click",
            "args": {"x": 120, "y": 240, "button": "left"},
            "reason": "Testklick sichtbar vorbereiten",
        },
    )

    assert prepared.status_code == 200
    payload = prepared.json()
    assert payload["ok"] is True
    assert payload["requires_confirmation"] is True
    action = payload["action"]
    assert action["status"] == "pending_approval"
    assert action["action_type"] == "desktop.click"
    assert calls == []

    confirmed = client.post("/actions/confirm", json={"action_id": action["id"]})

    assert confirmed.status_code == 200
    data = confirmed.json()
    assert data["ok"] is True
    assert data["result"]["ok"] is True
    assert calls == [{"x": 120, "y": 240, "button": "left"}]


def test_w8_desktop_type_requires_confirmation_then_executes(client, monkeypatch, tmp_path):
    from services import desktop_control
    from services.runtime import db

    monkeypatch.setattr(db, "DB_PATH", tmp_path / "jarvis_runtime.db")
    calls: list[str] = []

    def fake_type_text(text: str) -> dict:
        calls.append(text)
        return {"ok": True, "action": "desktop.type_text", "chars": len(text)}

    monkeypatch.setattr(desktop_control, "type_text", fake_type_text)

    prepared = client.post(
        "/tools/run",
        json={"tool": "desktop.type_text", "args": {"text": "Hallo JARVIS"}},
    ).json()

    assert prepared["approval_required"] is True
    assert prepared["action"]["action_type"] == "desktop.type_text"
    assert calls == []

    confirmed = client.post("/actions/confirm", json={"action_id": prepared["action"]["id"]})

    assert confirmed.status_code == 200
    assert confirmed.json()["result"]["chars"] == 12
    assert calls == ["Hallo JARVIS"]


def test_w8_desktop_control_rejects_invalid_payload_before_approval(client, monkeypatch, tmp_path):
    from services.runtime import db

    monkeypatch.setattr(db, "DB_PATH", tmp_path / "jarvis_runtime.db")

    bad_click = client.post(
        "/tools/run", json={"tool": "desktop.click", "args": {"x": -1, "y": 10}}
    )
    bad_type = client.post("/tools/run", json={"tool": "desktop.type_text", "args": {"text": ""}})

    assert bad_click.status_code == 400
    assert bad_type.status_code == 400
