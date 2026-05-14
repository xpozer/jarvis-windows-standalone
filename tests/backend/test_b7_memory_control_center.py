from __future__ import annotations


def test_b7_memory_control_center_loads(client):
    response = client.get("/memory/control")

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert "facts" in data
    assert "sessions" in data
    assert data["controls"]["can_export"] is True
    assert data["controls"]["memory_enabled"] is True


def test_b7_memory_fact_create_list_delete(client):
    created = client.post(
        "/memory/facts",
        json={
            "fact_text": "JARVIS should keep memory visible and user controlled.",
            "workspace_id": "default",
            "tags": ["test", "memory"],
            "importance": 4,
        },
    )

    assert created.status_code == 200
    fact = created.json()["fact"]
    assert fact["text"] == "JARVIS should keep memory visible and user controlled."
    assert fact["workspace_id"] == "default"
    assert "test" in fact["tags"]

    facts = client.get("/memory/facts?limit=50").json()["facts"]
    assert any(item["id"] == fact["id"] for item in facts)

    deleted = client.delete(f"/memory/facts/{fact['id']}")
    assert deleted.status_code == 200
    assert deleted.json()["deleted"] == fact["id"]


def test_b7_memory_fact_create_requires_text(client):
    response = client.post("/memory/facts", json={"fact_text": ""})

    assert response.status_code == 400


def test_b7_memory_export(client):
    client.post(
        "/memory/facts",
        json={
            "fact_text": "Export should include visible memory facts.",
            "workspace_id": "default",
        },
    )

    response = client.get("/memory/export?limit=50")

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["export"]["version"] == 1
    assert "facts" in data["export"]
    assert data["export"]["counts"]["facts"] >= 1


def test_b7_memory_control_page_route(client):
    response = client.get("/memory.html")

    assert response.status_code == 200
