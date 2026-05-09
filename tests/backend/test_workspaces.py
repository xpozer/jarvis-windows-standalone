"""W1 Workspace Layer — basic API tests."""

from __future__ import annotations


def test_list_workspaces_returns_seeded_defaults(client, monkeypatch, tmp_path):
    from services.runtime import conversations

    monkeypatch.setattr(conversations, "DB_PATH", tmp_path / "jarvis_runtime.db")
    res = client.get("/workspaces")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    ids = {w["id"] for w in data["workspaces"]}
    assert {"default", "arbeit", "sap-vde", "lernen", "code", "privat", "system"}.issubset(ids)


def test_get_specific_workspace(client, monkeypatch, tmp_path):
    from services.runtime import conversations

    monkeypatch.setattr(conversations, "DB_PATH", tmp_path / "jarvis_runtime.db")
    res = client.get("/workspaces/arbeit")
    assert res.status_code == 200
    data = res.json()
    assert data["workspace"]["id"] == "arbeit"
    assert data["workspace"]["built_in"] is True


def test_unknown_workspace_returns_404(client, monkeypatch, tmp_path):
    from services.runtime import conversations

    monkeypatch.setattr(conversations, "DB_PATH", tmp_path / "jarvis_runtime.db")
    res = client.get("/workspaces/nope")
    assert res.status_code == 404


def test_memory_sessions_accepts_workspace_filter(client, monkeypatch, tmp_path):
    from services.runtime import conversations

    monkeypatch.setattr(conversations, "DB_PATH", tmp_path / "jarvis_runtime.db")
    # Just verify the param doesn't crash and returns ok
    res = client.get("/memory/sessions?workspace_id=arbeit")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["workspace_id"] == "arbeit"


def test_memory_search_accepts_workspace_filter(client, monkeypatch, tmp_path):
    from services.runtime import conversations

    monkeypatch.setattr(conversations, "DB_PATH", tmp_path / "jarvis_runtime.db")
    res = client.get("/memory/search?q=test&workspace_id=arbeit")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["workspace_id"] == "arbeit"
