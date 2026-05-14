from __future__ import annotations


def patch_dictation_files(monkeypatch, tmp_path):
    from services import approval_center, dictation, dictation_hotkey

    monkeypatch.setattr(dictation, "DICTATION_STATE_FILE", tmp_path / "dictation_state.json")
    monkeypatch.setattr(dictation, "DICTATION_DRAFTS_FILE", tmp_path / "dictation_drafts.json")
    monkeypatch.setattr(
        dictation, "DICTATION_INSERT_PLANS_FILE", tmp_path / "dictation_insert_plans.json"
    )
    monkeypatch.setattr(
        dictation_hotkey, "HOTKEY_STATE_FILE", tmp_path / "dictation_hotkey_state.json"
    )
    monkeypatch.setattr(approval_center, "APPROVALS_FILE", tmp_path / "approval_center.json")
    return dictation, approval_center


def create_approved_plan(client):
    draft = client.post("/dictation/drafts", json={"text": "approved clipboard text"}).json()[
        "draft"
    ]
    plan = client.post(
        f"/dictation/drafts/{draft['id']}/insert-plan",
        json={"target_app": "active_app", "method": "planned_direct_insert"},
    ).json()["plan"]
    approval_result = client.post(f"/dictation/insert-plans/{plan['id']}/approval", json={}).json()
    approval_id = approval_result["approval"]["id"]
    client.post(f"/approvals/{approval_id}/approve", json={"reason": "test approved"})
    return plan, approval_id


def test_b7_completion_clipboard_executor_requires_approval(client, monkeypatch, tmp_path):
    patch_dictation_files(monkeypatch, tmp_path)
    draft = client.post("/dictation/drafts", json={"text": "not approved"}).json()["draft"]
    plan = client.post(
        f"/dictation/drafts/{draft['id']}/insert-plan", json={"method": "planned_direct_insert"}
    ).json()["plan"]

    response = client.post(f"/dictation/insert-plans/{plan['id']}/execute-clipboard")

    assert response.status_code == 409
    assert response.json()["detail"]["error"] == "approval is required before execution"


def test_b7_completion_clipboard_executor_requires_approved_status(client, monkeypatch, tmp_path):
    patch_dictation_files(monkeypatch, tmp_path)
    draft = client.post("/dictation/drafts", json={"text": "pending only"}).json()["draft"]
    plan = client.post(
        f"/dictation/drafts/{draft['id']}/insert-plan", json={"method": "planned_direct_insert"}
    ).json()["plan"]
    client.post(f"/dictation/insert-plans/{plan['id']}/approval", json={})

    response = client.post(f"/dictation/insert-plans/{plan['id']}/execute-clipboard")

    assert response.status_code == 409
    assert response.json()["detail"]["error"] == "approval is not approved"


def test_b7_completion_clipboard_executor_returns_text_after_approval(
    client, monkeypatch, tmp_path
):
    patch_dictation_files(monkeypatch, tmp_path)
    plan, approval_id = create_approved_plan(client)

    response = client.post(f"/dictation/insert-plans/{plan['id']}/execute-clipboard")

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["clipboard_text"] == "approved clipboard text"
    assert data["execution"]["method"] == "clipboard_review"
    assert data["execution"]["direct_insert_enabled"] is False
    assert data["plan"]["approval_id"] == approval_id
    assert data["plan"]["status"] == "clipboard_ready"


def test_b7_completion_status_counts_executed_clipboard_plan(client, monkeypatch, tmp_path):
    patch_dictation_files(monkeypatch, tmp_path)
    plan, _approval_id = create_approved_plan(client)
    client.post(f"/dictation/insert-plans/{plan['id']}/execute-clipboard")

    status = client.get("/dictation/status").json()

    assert status["executed_plan_count"] == 1
    assert status["safety"]["clipboard_executor_requires_approval"] is True
    assert status["safety"]["direct_insert_enabled"] is False


def test_b7_completion_hotkey_runner_skeleton_file_exists():
    from pathlib import Path

    assert Path("scripts/JARVIS_HOTKEY_RUNNER.ps1").exists()
