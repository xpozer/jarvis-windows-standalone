from __future__ import annotations


def patch_dictation_files(monkeypatch, tmp_path):
    from services import approval_center, dictation

    monkeypatch.setattr(dictation, "DICTATION_STATE_FILE", tmp_path / "dictation_state.json")
    monkeypatch.setattr(dictation, "DICTATION_DRAFTS_FILE", tmp_path / "dictation_drafts.json")
    monkeypatch.setattr(
        dictation, "DICTATION_INSERT_PLANS_FILE", tmp_path / "dictation_insert_plans.json"
    )
    monkeypatch.setattr(approval_center, "APPROVALS_FILE", tmp_path / "approval_center.json")
    return dictation


def test_b7_insert_plan_has_approval_fields(client, monkeypatch, tmp_path):
    patch_dictation_files(monkeypatch, tmp_path)

    draft = client.post("/dictation/drafts", json={"text": "hello approval"}).json()["draft"]
    response = client.post(
        f"/dictation/drafts/{draft['id']}/insert-plan",
        json={"target_app": "notepad", "method": "planned_direct_insert"},
    )

    assert response.status_code == 200
    plan = response.json()["plan"]
    assert plan["approval_required"] is True
    assert plan["approval_id"] is None
    assert plan["approval_status"] is None
    assert plan["direct_insert_enabled"] is False


def test_b7_insert_plan_can_request_approval(client, monkeypatch, tmp_path):
    patch_dictation_files(monkeypatch, tmp_path)

    draft = client.post("/dictation/drafts", json={"text": "insert this safely"}).json()["draft"]
    plan = client.post(
        f"/dictation/drafts/{draft['id']}/insert-plan",
        json={"target_app": "active_app", "method": "planned_direct_insert"},
    ).json()["plan"]

    response = client.post(
        f"/dictation/insert-plans/{plan['id']}/approval", json={"reason": "test"}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["already_requested"] is False
    assert data["approval"]["status"] == "pending"
    assert data["approval"]["risk_level"] == "medium"
    assert data["approval"]["action_type"] == "dictation.insert_plan"
    assert data["approval"]["payload"]["plan_id"] == plan["id"]
    assert data["approval"]["payload"]["direct_insert_enabled"] is False
    assert data["plan"]["status"] == "awaiting_approval"
    assert data["plan"]["approval_id"] == data["approval"]["id"]

    approvals = client.get("/approvals?status=pending").json()
    assert approvals["count"] == 1
    assert approvals["items"][0]["id"] == data["approval"]["id"]


def test_b7_insert_plan_approval_is_idempotent(client, monkeypatch, tmp_path):
    patch_dictation_files(monkeypatch, tmp_path)

    draft = client.post("/dictation/drafts", json={"text": "same approval"}).json()["draft"]
    plan = client.post(
        f"/dictation/drafts/{draft['id']}/insert-plan", json={"method": "planned_direct_insert"}
    ).json()["plan"]

    first = client.post(f"/dictation/insert-plans/{plan['id']}/approval", json={}).json()
    second = client.post(f"/dictation/insert-plans/{plan['id']}/approval", json={}).json()

    assert first["approval"]["id"] == second["approval"]["id"]
    assert second["already_requested"] is True
    assert client.get("/approvals?status=pending").json()["count"] == 1


def test_b7_insert_plan_approval_requires_plan(client, monkeypatch, tmp_path):
    patch_dictation_files(monkeypatch, tmp_path)

    response = client.post("/dictation/insert-plans/missing/approval", json={})

    assert response.status_code == 404


def test_b7_status_counts_approval_linked_plans(client, monkeypatch, tmp_path):
    patch_dictation_files(monkeypatch, tmp_path)

    draft = client.post("/dictation/drafts", json={"text": "count approval"}).json()["draft"]
    plan = client.post(
        f"/dictation/drafts/{draft['id']}/insert-plan", json={"method": "planned_direct_insert"}
    ).json()["plan"]
    client.post(f"/dictation/insert-plans/{plan['id']}/approval", json={})

    status = client.get("/dictation/status").json()

    assert status["insert_plan_count"] == 1
    assert status["approval_linked_plan_count"] == 1
    assert status["safety"]["approval_required_for_direct_insert"] is True
