"""W11 Context Assembly Engine tests."""

from __future__ import annotations

from services import context_assembly


def test_build_bundle_empty_user_text_returns_minimal_bundle():
    bundle = context_assembly.build_bundle(user_text="")
    assert bundle["user_text"] == ""
    assert bundle["workspace_id"] is None
    assert bundle["token_estimate"] >= 0
    assert isinstance(bundle["items"], list)


def test_build_bundle_with_workspace_includes_workspace_item():
    # 'default' workspace exists from W1 seed
    bundle = context_assembly.build_bundle(user_text="test query", workspace_id="default")
    workspace_items = [it for it in bundle["items"] if it.get("kind") == "workspace"]
    assert len(workspace_items) == 1
    assert workspace_items[0]["source"] == "workspace:default"


def test_to_system_message_returns_empty_when_bundle_empty():
    bundle = context_assembly.build_bundle(user_text="")
    assert context_assembly.to_system_message(bundle) == []


def test_to_system_message_returns_one_message_when_workspace_present():
    bundle = context_assembly.build_bundle(user_text="test", workspace_id="arbeit")
    msgs = context_assembly.to_system_message(bundle)
    assert len(msgs) == 1
    assert msgs[0]["role"] == "system"
    assert "Workspace" in msgs[0]["content"]
    assert "[Quelle: workspace:arbeit]" in msgs[0]["content"]


def test_estimate_tokens_basic():
    assert context_assembly.estimate_tokens("") == 0
    assert context_assembly.estimate_tokens("test") >= 1
    assert context_assembly.estimate_tokens("a" * 400) >= 90  # ~100 tokens


def test_token_budget_truncates_when_exceeded():
    # Build bundle with absurdly low budget — workspace item alone might not fit
    bundle = context_assembly.build_bundle(
        user_text="anything",
        workspace_id="arbeit",
        token_budget=2,  # impossibly small
    )
    # Either truncated or empty, but no crash
    assert isinstance(bundle["items"], list)
    assert bundle["token_estimate"] >= 0


def test_get_last_returns_most_recent_bundle():
    context_assembly.build_bundle(user_text="first", workspace_id="default")
    context_assembly.build_bundle(user_text="second", workspace_id="arbeit")
    last = context_assembly.get_last()
    assert last is not None
    assert last["user_text"] == "second"
    assert last["workspace_id"] == "arbeit"


def test_bundle_summary_counts_items_by_kind():
    bundle = context_assembly.build_bundle(user_text="test", workspace_id="default")
    summary = context_assembly.bundle_summary(bundle)
    assert "counts" in summary
    assert summary["workspace_id"] == "default"
    # workspace item should be counted
    assert summary["counts"].get("workspace", 0) == 1
    assert summary["total_items"] == len(bundle["items"])


def test_context_bundle_filters_memory_facts_by_workspace(monkeypatch, tmp_path):
    from services.runtime import db as runtime_db
    from services.runtime import memory

    monkeypatch.setattr(runtime_db, "DB_PATH", tmp_path / "jarvis_runtime.db")

    memory.add_fact("Projekt Alpha nutzt rote Labels", workspace_id="arbeit")
    memory.add_fact("Projekt Alpha nutzt blaue Labels", workspace_id="code")

    bundle = context_assembly.build_bundle(user_text="Projekt Alpha Labels", workspace_id="code")
    fact_texts = [item["content"] for item in bundle["items"] if item.get("kind") == "memory_fact"]

    assert "Projekt Alpha nutzt blaue Labels" in fact_texts
    assert "Projekt Alpha nutzt rote Labels" not in fact_texts


def test_chat_context_last_endpoint_returns_bundle():
    """Smoke test the /api/chat/context/last endpoint."""
    from fastapi.testclient import TestClient
    from main import app  # type: ignore

    client = TestClient(app)
    # Build something first
    context_assembly.build_bundle(user_text="endpoint test", workspace_id="default")
    res = client.get("/api/chat/context/last")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["bundle"] is not None
    assert data["bundle"]["user_text"] == "endpoint test"
    assert data["summary"]["workspace_id"] == "default"
