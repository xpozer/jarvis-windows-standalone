from __future__ import annotations


def test_b7_friendly_diagcenter_maps_ok_check():
    from services import friendly_diagcenter

    item = friendly_diagcenter.friendly_item({"name": "Backend Health", "ok": True})

    assert item["severity"] == "ok"
    assert item["repair_hint"]["available"] is False
    assert item["next_steps"] == ["No action needed right now."]


def test_b7_friendly_diagcenter_maps_dependency_issue():
    from services import friendly_diagcenter

    item = friendly_diagcenter.friendly_item(
        {"name": "Dependencies", "ok": False, "error": "missing package"}
    )

    assert item["severity"] == "action_needed"
    assert item["repair_hint"]["available"] is True
    assert item["repair_hint"]["risk_level"] == "medium"
    assert "setup" in " ".join(item["next_steps"]).lower()


def test_b7_friendly_diagcenter_maps_port_issue():
    from services import friendly_diagcenter

    item = friendly_diagcenter.friendly_item(
        {"name": "Ports", "ok": False, "error": "port blocked"}
    )

    assert item["severity"] == "critical"
    assert item["repair_hint"]["risk_level"] == "medium"
    assert "port" in item["explanation"].lower()


def test_b7_friendly_diagcenter_endpoint(client, monkeypatch):
    from services import friendly_diagcenter

    monkeypatch.setattr(
        friendly_diagcenter.system_service,
        "api_diagnostic_center",
        lambda: {
            "ok": False,
            "summary": {"checks_total": 2, "checks_failed": 1},
            "checks": [
                {"name": "Backend Health", "ok": True},
                {"name": "Dependencies", "ok": False, "error": "missing package"},
            ],
        },
    )

    response = client.get("/diagnostics/friendly")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "action_needed"
    assert data["counts"]["total"] == 2
    assert data["counts"]["ok"] == 1
    assert data["counts"]["action_needed"] == 1
    assert data["recommended_focus"][0]["severity"] == "action_needed"


def test_b7_friendly_diagnostics_page_route(client):
    response = client.get("/diagnostics.html")

    assert response.status_code == 200
