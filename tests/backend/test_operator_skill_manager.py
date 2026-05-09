"""W4 Skill Manager — API Tests."""
from __future__ import annotations

import json


def test_list_skills_empty(client, monkeypatch, tmp_path):
    from services import skill_manager

    monkeypatch.setattr(skill_manager, "SKILLS_FILE", tmp_path / "skills.json")
    res = client.get("/skills/list")
    assert res.status_code == 200
    assert res.json()["skills"] == []


def test_create_skill(client, monkeypatch, tmp_path):
    from services import skill_manager

    monkeypatch.setattr(skill_manager, "SKILLS_FILE", tmp_path / "skills.json")
    res = client.post("/skills/create", json={"name": "TestSkill", "content": "# Test"})
    assert res.status_code == 200
    data = res.json()
    assert data["name"] == "TestSkill"
    assert "id" in data

    list_res = client.get("/skills/list")
    assert list_res.status_code == 200
    skills = list_res.json()["skills"]
    assert any(s["name"] == "TestSkill" for s in skills)


def test_get_skill(client, monkeypatch, tmp_path):
    from services import skill_manager

    monkeypatch.setattr(skill_manager, "SKILLS_FILE", tmp_path / "skills.json")
    create_res = client.post("/skills/create", json={"name": "GetSkill", "content": "# Content"})
    skill_id = create_res.json()["id"]

    res = client.get(f"/skills/{skill_id}")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    skill = data["skill"]
    assert skill["id"] == skill_id
    # W4-Felder vorhanden
    assert "active" in skill
    assert "risk_level" in skill
    assert "required_tools" in skill
    assert "triggers" in skill
    assert "description" in skill


def test_toggle_skill(client, monkeypatch, tmp_path):
    from services import skill_manager

    monkeypatch.setattr(skill_manager, "SKILLS_FILE", tmp_path / "skills.json")
    create_res = client.post("/skills/create", json={"name": "ToggleSkill", "content": "# T"})
    skill_id = create_res.json()["id"]

    res = client.patch(f"/skills/{skill_id}/toggle")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["skill"]["active"] is False


def test_toggle_skill_twice(client, monkeypatch, tmp_path):
    from services import skill_manager

    monkeypatch.setattr(skill_manager, "SKILLS_FILE", tmp_path / "skills.json")
    create_res = client.post("/skills/create", json={"name": "Toggle2Skill", "content": "# T"})
    skill_id = create_res.json()["id"]

    client.patch(f"/skills/{skill_id}/toggle")
    res = client.patch(f"/skills/{skill_id}/toggle")
    assert res.status_code == 200
    assert res.json()["skill"]["active"] is True


def test_update_meta(client, monkeypatch, tmp_path):
    from services import skill_manager

    monkeypatch.setattr(skill_manager, "SKILLS_FILE", tmp_path / "skills.json")
    create_res = client.post("/skills/create", json={"name": "MetaSkill", "content": "# M"})
    skill_id = create_res.json()["id"]

    res = client.patch(
        f"/skills/{skill_id}/meta",
        json={"risk_level": "high", "triggers": ["auftrag", "aufgabe"]},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    skill = data["skill"]
    assert skill["risk_level"] == "high"
    assert "auftrag" in skill["triggers"]


def test_test_trigger_match(client, monkeypatch, tmp_path):
    from services import skill_manager

    monkeypatch.setattr(skill_manager, "SKILLS_FILE", tmp_path / "skills.json")
    create_res = client.post("/skills/create", json={"name": "TriggerSkill", "content": "# T"})
    skill_id = create_res.json()["id"]
    client.patch(f"/skills/{skill_id}/meta", json={"triggers": ["hallo", "start"]})

    res = client.post(f"/skills/{skill_id}/test-trigger", json={"trigger": "hallo"})
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["match"] is True


def test_test_trigger_no_match(client, monkeypatch, tmp_path):
    from services import skill_manager

    monkeypatch.setattr(skill_manager, "SKILLS_FILE", tmp_path / "skills.json")
    create_res = client.post("/skills/create", json={"name": "NoMatchSkill", "content": "# N"})
    skill_id = create_res.json()["id"]

    res = client.post(f"/skills/{skill_id}/test-trigger", json={"trigger": "unbekannt"})
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["match"] is False


def test_delete_skill(client, monkeypatch, tmp_path):
    from services import skill_manager

    monkeypatch.setattr(skill_manager, "SKILLS_FILE", tmp_path / "skills.json")
    client.post("/skills/create", json={"name": "DelSkill", "content": "# D"})

    del_res = client.delete("/skills/DelSkill")
    assert del_res.status_code == 200
    assert del_res.json()["deleted"] == 1

    list_res = client.get("/skills/list")
    assert not any(s["name"] == "DelSkill" for s in list_res.json()["skills"])


def test_unknown_skill_404(client, monkeypatch, tmp_path):
    from services import skill_manager

    monkeypatch.setattr(skill_manager, "SKILLS_FILE", tmp_path / "skills.json")
    res = client.get("/skills/nope")
    assert res.status_code == 404


def test_reload_skills(client, monkeypatch, tmp_path):
    from services import skill_manager

    monkeypatch.setattr(skill_manager, "SKILLS_FILE", tmp_path / "skills.json")
    res = client.post("/skills/reload")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
