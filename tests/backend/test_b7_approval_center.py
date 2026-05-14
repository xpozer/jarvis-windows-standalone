from __future__ import annotations


def patch_approval_file(monkeypatch, tmp_path):
    from services import approval_center

    monkeypatch.setattr(approval_center, "APPROVALS_FILE", tmp_path / "approval_center.json")
    return approval_center


def test_b7_approval_status_defaults(client, monkeypatch, tmp_path):
    patch_approval_file(monkeypatch, tmp_path)

    response = client.get("/approvals/status")

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["pending_count"] == 0
    assert "high" in data["risk_levels"]


def test_b7_approval_request_and_list(client, monkeypatch, tmp_path):
    patch_approval_file(monkeypatch, tmp_path)

    response = client.post(
        "/approvals",
        json={
            "title": "Run controlled insert",
            "description": "Insert dictation text into active app",
            "risk_level": "medium",
            "action_type": "dictation.insert_plan",
            "payload": {"target_app": "notepad"},
            "source": "test",
        },
    )

    assert response.status_code == 200
    approval = response.json()["approval"]
    assert approval["status"] == "pending"
    assert approval["risk_level"] == "medium"

    listed = client.get("/approvals?status=pending").json()
    assert listed["count"] == 1
    assert listed["items"][0]["id"] == approval["id"]


def test_b7_approval_requires_title(client, monkeypatch, tmp_path):
    patch_approval_file(monkeypatch, tmp_path)

    response = client.post("/approvals", json={"title": ""})

    assert response.status_code == 400


def test_b7_approval_approve(client, monkeypatch, tmp_path):
    patch_approval_file(monkeypatch, tmp_path)
    approval = client.post("/approvals", json={"title": "Approve me", "risk_level": "low"}).json()[
        "approval"
    ]

    response = client.post(f"/approvals/{approval['id']}/approve", json={"reason": "looks safe"})

    assert response.status_code == 200
    data = response.json()["approval"]
    assert data["status"] == "approved"
    assert data["decision_reason"] == "looks safe"
    assert data["decided_at"]


def test_b7_approval_deny(client, monkeypatch, tmp_path):
    patch_approval_file(monkeypatch, tmp_path)
    approval = client.post("/approvals", json={"title": "Deny me", "risk_level": "high"}).json()[
        "approval"
    ]

    response = client.post(f"/approvals/{approval['id']}/deny", json={"reason": "too risky"})

    assert response.status_code == 200
    data = response.json()["approval"]
    assert data["status"] == "denied"
    assert data["decision_reason"] == "too risky"


def test_b7_approval_cannot_decide_twice(client, monkeypatch, tmp_path):
    patch_approval_file(monkeypatch, tmp_path)
    approval = client.post("/approvals", json={"title": "Once"}).json()["approval"]
    client.post(f"/approvals/{approval['id']}/approve", json={})

    response = client.post(f"/approvals/{approval['id']}/deny", json={})

    assert response.status_code == 400
    assert response.json()["detail"]["error"] == "approval already decided"


def test_b7_approval_clear_decided_keeps_pending(client, monkeypatch, tmp_path):
    patch_approval_file(monkeypatch, tmp_path)
    approved = client.post("/approvals", json={"title": "Approved"}).json()["approval"]
    pending = client.post("/approvals", json={"title": "Pending"}).json()["approval"]
    client.post(f"/approvals/{approved['id']}/approve", json={})

    response = client.delete("/approvals/decided")

    assert response.status_code == 200
    data = response.json()
    assert data["removed"] == 1
    assert data["pending_count"] == 1
    assert data["items"][0]["id"] == pending["id"]
