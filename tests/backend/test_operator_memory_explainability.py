"""W5 Memory Explainability — API Tests."""
from __future__ import annotations


def _patch(monkeypatch, tmp_path):
    from services.runtime import conversations, db as runtime_db
    db_file = tmp_path / "jarvis_runtime.db"
    monkeypatch.setattr(conversations, "DB_PATH", db_file)
    monkeypatch.setattr(runtime_db, "DB_PATH", db_file)


def test_explain_empty_result(client, monkeypatch, tmp_path):
    _patch(monkeypatch, tmp_path)
    res = client.get("/memory/explain?q=quantenphysik")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["total_facts"] == 0
    assert data["total_conversations"] == 0
    assert data["query"] == "quantenphysik"


def test_explain_with_fact(client, monkeypatch, tmp_path):
    _patch(monkeypatch, tmp_path)
    from services.runtime import memory as mem_store
    mem_store.add_fact("JARVIS ist ein lokaler Assistent", source_type="manual", source_ref="test", confidence=0.9)

    res = client.get("/memory/explain?q=JARVIS")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["total_facts"] >= 1
    fact = data["facts"][0]
    assert "source_type" in fact
    assert "confidence" in fact
    assert "workspace_id" in fact
    assert "created_at" in fact


def test_explain_missing_query(client, monkeypatch, tmp_path):
    _patch(monkeypatch, tmp_path)
    res = client.get("/memory/explain?q=")
    assert res.status_code == 400


def test_forget_preview(client, monkeypatch, tmp_path):
    _patch(monkeypatch, tmp_path)
    from services.runtime import memory as mem_store
    mem_store.add_fact("Elektroinstallation im Keller pruefen", source_type="manual")

    res = client.get("/memory/forget-preview?topic=Elektroinstallation")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert "facts" in data
    assert "sessions" in data
    assert "fact_count" in data
    assert "warning" in data
    assert data["fact_count"] >= 1


def test_forget_preview_empty(client, monkeypatch, tmp_path):
    _patch(monkeypatch, tmp_path)
    res = client.get("/memory/forget-preview?topic=xyznonexistent999")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["fact_count"] == 0


def test_forget_confirm_facts(client, monkeypatch, tmp_path):
    _patch(monkeypatch, tmp_path)
    from services.runtime import memory as mem_store
    fact = mem_store.add_fact("Test-Fakt zum Loeschen", source_type="manual")
    fact_id = fact["id"]

    res = client.post("/memory/forget", json={"fact_ids": [fact_id], "session_ids": []})
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert fact_id in data["deleted_facts"]
    assert data["total_deleted"] == 1


def test_forget_confirm_no_ids(client, monkeypatch, tmp_path):
    _patch(monkeypatch, tmp_path)
    res = client.post("/memory/forget", json={"fact_ids": [], "session_ids": []})
    assert res.status_code == 400


def test_workspace_summary_global(client, monkeypatch, tmp_path):
    _patch(monkeypatch, tmp_path)
    res = client.get("/memory/workspace-summary")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert "total" in data
    assert "workspaces" in data


def test_workspace_summary_specific(client, monkeypatch, tmp_path):
    _patch(monkeypatch, tmp_path)
    from services.runtime import memory as mem_store
    mem_store.add_fact("Arbeit Fakt", source_type="manual", workspace_id="arbeit")

    res = client.get("/memory/workspace-summary?workspace_id=arbeit")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["workspace_id"] == "arbeit"
    assert data["facts"] >= 1


def test_delete_session_audited(client, monkeypatch, tmp_path):
    _patch(monkeypatch, tmp_path)
    from services.runtime import conversations
    conversations.init_conversations()
    sid = conversations.ensure_session(None, "Test Session")
    deleted = conversations.delete_session(sid)
    assert deleted is True


def test_fact_workspace_field(client, monkeypatch, tmp_path):
    _patch(monkeypatch, tmp_path)
    from services.runtime import memory as mem_store
    mem_store.add_fact("Workspace-Test Fakt", source_type="manual", workspace_id="code")
    facts = mem_store.search_facts("Workspace-Test", workspace_id="code")
    assert len(facts) >= 1
    assert facts[0]["workspace_id"] == "code"

    # Should not appear in arbeit workspace
    facts_other = mem_store.search_facts("Workspace-Test", workspace_id="arbeit")
    assert len(facts_other) == 0
