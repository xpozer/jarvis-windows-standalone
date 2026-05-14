from __future__ import annotations


def patch_document_chat_files(monkeypatch, tmp_path):
    from services import document_chat

    root = tmp_path / "document_chat"
    uploads = root / "uploads"
    uploads.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(document_chat, "DOCUMENT_CHAT_DIR", root)
    monkeypatch.setattr(document_chat, "DOCUMENT_CHAT_UPLOADS", uploads)
    monkeypatch.setattr(document_chat, "DOCUMENT_CHAT_INDEX_FILE", root / "index.json")
    return document_chat


def test_b7_document_chat_status_defaults(client, monkeypatch, tmp_path):
    patch_document_chat_files(monkeypatch, tmp_path)

    response = client.get("/document-chat/status")

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["document_count"] == 0
    assert data["chunk_count"] == 0
    assert ".pdf" in data["allowed_suffixes"]


def test_b7_document_chat_ingests_text_file(client, monkeypatch, tmp_path):
    patch_document_chat_files(monkeypatch, tmp_path)

    response = client.post(
        "/document-chat/documents",
        files={
            "file": (
                "example.txt",
                b"This document explains JARVIS local document chat.",
                "text/plain",
            )
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["document"]["filename"] == "example.txt"
    assert data["chunks_created"] >= 1

    documents = client.get("/document-chat/documents").json()
    assert documents["documents"][0]["filename"] == "example.txt"
    assert documents["chunk_count"] >= 1


def test_b7_document_chat_rejects_unsupported_file(client, monkeypatch, tmp_path):
    patch_document_chat_files(monkeypatch, tmp_path)

    response = client.post(
        "/document-chat/documents",
        files={"file": ("malware.exe", b"nope", "application/octet-stream")},
    )

    assert response.status_code == 400
    assert response.json()["detail"]["error"] == "unsupported file type"


def test_b7_document_chat_ask_uses_sources(client, monkeypatch, tmp_path):
    document_chat = patch_document_chat_files(monkeypatch, tmp_path)

    monkeypatch.setattr(
        document_chat,
        "call_llm",
        lambda messages, model, temperature=0.15, stream=False: "JARVIS can answer local document questions. [S1]",
    )

    client.post(
        "/document-chat/documents",
        files={
            "file": (
                "manual.txt",
                b"JARVIS can answer local document questions with source IDs.",
                "text/plain",
            )
        },
    )

    response = client.post(
        "/document-chat/ask", json={"question": "What can JARVIS answer?", "limit": 4}
    )

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert "[S1]" in data["answer"]
    assert data["sources"]
    assert data["sources"][0]["source_id"] == "S1"


def test_b7_document_chat_ask_requires_question(client, monkeypatch, tmp_path):
    patch_document_chat_files(monkeypatch, tmp_path)

    response = client.post("/document-chat/ask", json={"question": ""})

    assert response.status_code == 400


def test_b7_document_chat_reset_index(client, monkeypatch, tmp_path):
    patch_document_chat_files(monkeypatch, tmp_path)
    client.post(
        "/document-chat/documents",
        files={"file": ("example.txt", b"hello world", "text/plain")},
    )

    response = client.delete("/document-chat/index")

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["documents"] == []
    assert data["chunk_count"] == 0


def test_b12_document_chat_filters_sources_by_workspace(client, monkeypatch, tmp_path):
    document_chat = patch_document_chat_files(monkeypatch, tmp_path)
    monkeypatch.setattr(
        document_chat,
        "call_llm",
        lambda messages, model, temperature=0.15, stream=False: "Found workspace source. [S1]",
    )

    client.post(
        "/document-chat/documents?workspace_id=work",
        files={"file": ("work.txt", b"Alpha document for work workspace.", "text/plain")},
    )
    client.post(
        "/document-chat/documents?workspace_id=private",
        files={"file": ("private.txt", b"Alpha document for private workspace.", "text/plain")},
    )

    response = client.post(
        "/document-chat/ask",
        json={"question": "Alpha document", "workspace_id": "work"},
    )

    assert response.status_code == 200
    data = response.json()
    assert [source["filename"] for source in data["sources"]] == ["work.txt"]
    assert data["sources"][0]["workspace_id"] == "work"
