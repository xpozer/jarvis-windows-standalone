from __future__ import annotations


def test_w10_vault_status_masks_provider_keys(client, monkeypatch, tmp_path):
    from services import vault

    monkeypatch.setattr(vault, "CREDENTIAL_VAULT_FILE", tmp_path / "credential_vault.json")
    monkeypatch.setitem(vault.PROVIDER_CONFIG["openai"], "api_key", "sk-test-secret-123")

    response = client.get("/vault/status")

    assert response.status_code == 200
    data = response.json()
    openai = next(item for item in data["credentials"] if item["id"] == "openai")
    assert openai["status"] == "present"
    assert openai["masked"].startswith("sk-")
    assert "sk-test-secret-123" not in response.text


def test_w10_store_credential_never_returns_or_persists_plain_secret(client, monkeypatch, tmp_path):
    from services import vault

    vault_file = tmp_path / "credential_vault.json"
    monkeypatch.setattr(vault, "CREDENTIAL_VAULT_FILE", vault_file)

    response = client.post(
        "/vault/credentials",
        json={"id": "sap", "secret": "super-geheim-987", "label": "SAP Test"},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == "sap"
    assert data["status"] == "present"
    assert "super-geheim-987" not in response.text
    assert "super-geheim-987" not in vault_file.read_text(encoding="utf-8")
    assert "secret_hash" in vault_file.read_text(encoding="utf-8")


def test_w10_workspace_tool_permission_can_deny_tool_run(client, monkeypatch, tmp_path):
    from services import vault

    monkeypatch.setattr(vault, "TOOL_PERMISSIONS_FILE", tmp_path / "tool_permissions.json")

    denied = client.patch(
        "/vault/permissions",
        json={"workspace_id": "work-a", "tool_id": "filesystem.list_dir", "access": "none"},
    )
    assert denied.status_code == 200

    blocked = client.post(
        "/tools/run",
        json={"tool": "filesystem.list_dir", "args": {"path": "."}, "workspace_id": "work-a"},
    )

    assert blocked.status_code == 403
    assert "Workspace Zugriff" in blocked.json()["detail"]


def test_w10_workspace_tool_permission_allows_sufficient_access(client, monkeypatch, tmp_path):
    from services import vault

    monkeypatch.setattr(vault, "TOOL_PERMISSIONS_FILE", tmp_path / "tool_permissions.json")
    client.patch(
        "/vault/permissions",
        json={"workspace_id": "work-a", "tool_id": "filesystem.list_dir", "access": "read"},
    )

    response = client.post(
        "/tools/run",
        json={"tool": "filesystem.list_dir", "args": {"path": "."}, "workspace_id": "work-a"},
    )

    assert response.status_code == 200
    assert response.json()["ok"] is True


def test_w10_tools_registry_declares_credentials_and_access(client):
    response = client.get("/tools/registry")

    assert response.status_code == 200
    tools = response.json()["tools"]
    desktop = next(item for item in tools if item.get("id") == "desktop.click")
    read_file = next(item for item in tools if item.get("id") == "filesystem.read_text")

    assert desktop["required_access"] == "full"
    assert read_file["required_access"] == "read"
    assert isinstance(desktop["required_credentials"], list)
