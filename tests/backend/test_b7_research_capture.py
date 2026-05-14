from __future__ import annotations


def patch_research_files(monkeypatch, tmp_path):
    from services import research_capture

    root = tmp_path / "research"
    root.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(research_capture, "RESEARCH_DIR", root)
    monkeypatch.setattr(research_capture, "RESEARCH_HISTORY_FILE", root / "history.json")
    return research_capture


def test_b7_research_status_defaults(client, monkeypatch, tmp_path):
    patch_research_files(monkeypatch, tmp_path)

    response = client.get("/research/status")

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["history_count"] == 0
    assert data["max_results"] == 10


def test_b7_research_ask_captures_sources(client, monkeypatch, tmp_path):
    research_capture = patch_research_files(monkeypatch, tmp_path)

    monkeypatch.setattr(
        research_capture.legacy_research,
        "search_web",
        lambda query, limit=6: [
            {
                "title": "Local first AI",
                "url": "https://example.com/local",
                "snippet": "Local first keeps data on device.",
            },
            {
                "title": "AI assistant privacy",
                "url": "https://example.com/privacy",
                "snippet": "Privacy improves with explicit consent.",
            },
        ],
    )
    monkeypatch.setattr(
        research_capture,
        "call_llm",
        lambda messages, model, temperature=0.2, stream=False: "Local first AI keeps more data on device [R1] and supports privacy controls [R2].",
    )

    response = client.post("/research/ask", json={"query": "local first AI benefits", "limit": 6})

    assert response.status_code == 200
    data = response.json()
    item = data["research"]
    assert data["ok"] is True
    assert item["query"] == "local first AI benefits"
    assert "[R1]" in item["answer"]
    assert item["sources"][0]["source_id"] == "R1"
    assert item["sources"][1]["source_id"] == "R2"

    history = client.get("/research/history").json()
    assert history["count"] == 1
    assert history["history"][0]["id"] == item["id"]


def test_b7_research_ask_requires_query(client, monkeypatch, tmp_path):
    patch_research_files(monkeypatch, tmp_path)

    response = client.post("/research/ask", json={"query": ""})

    assert response.status_code == 400


def test_b7_research_history_item(client, monkeypatch, tmp_path):
    research_capture = patch_research_files(monkeypatch, tmp_path)
    monkeypatch.setattr(
        research_capture.legacy_research,
        "search_web",
        lambda query, limit=6: [
            {"title": "One", "url": "https://example.com/one", "snippet": "One snippet"}
        ],
    )
    monkeypatch.setattr(research_capture, "call_llm", lambda *args, **kwargs: "Answer [R1]")

    created = client.post("/research/ask", json={"query": "one"}).json()["research"]
    response = client.get(f"/research/history/{created['id']}")

    assert response.status_code == 200
    assert response.json()["research"]["id"] == created["id"]


def test_b7_research_clear_history(client, monkeypatch, tmp_path):
    research_capture = patch_research_files(monkeypatch, tmp_path)
    monkeypatch.setattr(
        research_capture.legacy_research,
        "search_web",
        lambda query, limit=6: [
            {"title": "One", "url": "https://example.com/one", "snippet": "One snippet"}
        ],
    )
    monkeypatch.setattr(research_capture, "call_llm", lambda *args, **kwargs: "Answer [R1]")
    client.post("/research/ask", json={"query": "one"})

    response = client.delete("/research/history")

    assert response.status_code == 200
    assert response.json()["count"] == 0
    assert client.get("/research/history").json()["history"] == []


def test_b7_research_deduplicates_sources(monkeypatch, tmp_path):
    research_capture = patch_research_files(monkeypatch, tmp_path)

    sources = research_capture.normalize_sources(
        [
            {"title": "A", "url": "https://example.com/a", "snippet": "first"},
            {"title": "A duplicate", "url": "https://example.com/a", "snippet": "second"},
            {"title": "B", "url": "https://example.com/b", "snippet": "third"},
        ]
    )

    assert len(sources) == 2
    assert sources[0]["source_id"] == "R1"
    assert sources[1]["source_id"] == "R2"
