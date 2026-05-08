from __future__ import annotations


def test_tools_registry_exposes_o2_tool_envelope(client):
    response = client.get("/tools/registry")

    assert response.status_code == 200
    data = response.json()
    tools = data.get("tools")
    assert isinstance(tools, list)
    assert data.get("tool_call_envelope", {}).get("required") == ["tool", "args"]

    tool = next(item for item in tools if item.get("id") == "filesystem.list_dir")
    assert tool["risk"] == "low"
    assert tool["requires_approval"] is False
    assert "input_schema" in tool


def test_tools_run_executes_o2_list_dir_low_tool(client, tmp_path):
    (tmp_path / "alpha.txt").write_text("eins", encoding="utf-8")

    response = client.post(
        "/tools/run",
        json={
            "tool": "filesystem.list_dir",
            "args": {"path": str(tmp_path), "limit": 5},
            "reason": "Verzeichnis anzeigen",
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["tool_id"] == "filesystem.list_dir"
    assert data["requires_confirmation"] is False
    assert data["result"]["ok"] is True
    assert any(item["name"] == "alpha.txt" for item in data["result"]["items"])


def test_tools_run_executes_o2_read_text_alias(client, tmp_path):
    target = tmp_path / "notiz.txt"
    target.write_text("Hallo aus dem Tool", encoding="utf-8")

    response = client.post(
        "/tools/run",
        json={"tool": "filesystem.read_text", "args": {"path": str(target), "max_bytes": 2000}},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["tool_id"] == "filesystem.read_text"
    assert data["result"]["content"] == "Hallo aus dem Tool"


def test_tools_run_executes_o2_diagnostics_run_check(client):
    response = client.post(
        "/tools/run", json={"tool": "diagnostics.run_check", "args": {"scope": "basic"}}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["tool_id"] == "diagnostics.run_check"
    assert data["result"]["ok"] in {True, False}
    assert "checks" in data["result"]


def test_o2_tool_engine_blocks_unregistered_write_tools(client):
    response = client.post(
        "/tools/run",
        json={"tool": "filesystem.write_text", "args": {"path": "data/o2.txt", "content": "nope"}},
    )

    assert response.status_code == 403
    assert "nicht freigegeben" in response.json()["detail"]


def test_o2_tool_engine_writes_audit_start_and_success(client, tmp_path, monkeypatch):
    import audit_log

    audit_file = tmp_path / "audit_log.json"
    monkeypatch.setattr(audit_log, "AUDIT_FILE", audit_file)

    response = client.post(
        "/tools/run", json={"tool": "filesystem.list_dir", "args": {"path": str(tmp_path)}}
    )
    assert response.status_code == 200

    audit_response = client.get("/audit/log", params={"agent": "tools", "limit": 20})
    entries = audit_response.json()["entries"]
    actions = [entry["action"] for entry in entries]

    assert "tool_engine_start:filesystem.list_dir" in actions
    assert "tool_engine_success:filesystem.list_dir" in actions
