from __future__ import annotations


def test_b7_dictation_status_defaults_are_safe(client, monkeypatch, tmp_path):
    from services import dictation

    monkeypatch.setattr(dictation, "DICTATION_STATE_FILE", tmp_path / "dictation_state.json")
    monkeypatch.setattr(dictation, "DICTATION_DRAFTS_FILE", tmp_path / "dictation_drafts.json")

    response = client.get("/dictation/status")

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["state"]["active"] is False
    assert data["state"]["mode"] == "push_to_talk"
    assert data["safety"]["mic_default_off"] is True
    assert data["safety"]["push_to_talk_required"] is True
    assert data["safety"]["direct_insert_enabled"] is False


def test_b7_dictation_start_and_stop_session(client, monkeypatch, tmp_path):
    from services import dictation

    monkeypatch.setattr(dictation, "DICTATION_STATE_FILE", tmp_path / "dictation_state.json")
    monkeypatch.setattr(dictation, "DICTATION_DRAFTS_FILE", tmp_path / "dictation_drafts.json")

    started = client.post("/dictation/start", json={"source": "test"})
    assert started.status_code == 200
    start_data = started.json()
    assert start_data["state"]["active"] is True
    assert start_data["state"]["current_session_id"]

    stopped = client.post("/dictation/stop", json={"transcript": "hello world"})
    assert stopped.status_code == 200
    stop_data = stopped.json()
    assert stop_data["state"]["active"] is False
    assert stop_data["state"]["last_transcript"] == "hello world"


def test_b7_dictation_create_draft_and_mark_inserted(client, monkeypatch, tmp_path):
    from services import dictation

    monkeypatch.setattr(dictation, "DICTATION_STATE_FILE", tmp_path / "dictation_state.json")
    monkeypatch.setattr(dictation, "DICTATION_DRAFTS_FILE", tmp_path / "dictation_drafts.json")

    created = client.post("/dictation/drafts", json={"text": "dictated text", "target": "clipboard"})
    assert created.status_code == 200
    draft = created.json()["draft"]
    assert draft["text"] == "dictated text"
    assert draft["status"] == "draft"
    assert draft["insert_policy"] == "clipboard_review"

    listed = client.get("/dictation/drafts")
    assert listed.status_code == 200
    assert listed.json()["drafts"][0]["id"] == draft["id"]

    inserted = client.post(f"/dictation/drafts/{draft['id']}/inserted", json={"method": "clipboard_review"})
    assert inserted.status_code == 200
    assert inserted.json()["draft"]["status"] == "inserted"


def test_b7_dictation_rejects_empty_draft(client, monkeypatch, tmp_path):
    from services import dictation

    monkeypatch.setattr(dictation, "DICTATION_STATE_FILE", tmp_path / "dictation_state.json")
    monkeypatch.setattr(dictation, "DICTATION_DRAFTS_FILE", tmp_path / "dictation_drafts.json")

    response = client.post("/dictation/drafts", json={"text": "   "})

    assert response.status_code == 400


def test_b7_dictation_clear_drafts(client, monkeypatch, tmp_path):
    from services import dictation

    monkeypatch.setattr(dictation, "DICTATION_STATE_FILE", tmp_path / "dictation_state.json")
    monkeypatch.setattr(dictation, "DICTATION_DRAFTS_FILE", tmp_path / "dictation_drafts.json")
    client.post("/dictation/drafts", json={"text": "one"})

    response = client.delete("/dictation/drafts")

    assert response.status_code == 200
    assert response.json()["drafts"] == []
    assert client.get("/dictation/drafts").json()["drafts"] == []


def test_b7_dictation_transcribe_creates_review_draft(client, monkeypatch, tmp_path):
    from services import dictation, whisper_stt

    monkeypatch.setattr(dictation, "DICTATION_STATE_FILE", tmp_path / "dictation_state.json")
    monkeypatch.setattr(dictation, "DICTATION_DRAFTS_FILE", tmp_path / "dictation_drafts.json")
    monkeypatch.setattr(whisper_stt, "is_available", lambda: True)
    monkeypatch.setattr(
        whisper_stt,
        "transcribe",
        lambda audio_bytes, language="de": {
            "ok": True,
            "text": "transcribed text",
            "language": language or "de",
            "language_probability": 0.99,
            "duration": 1.0,
            "segments": [],
        },
    )

    response = client.post(
        "/dictation/transcribe?language=de&target=clipboard",
        files={"audio": ("sample.wav", b"fake wav bytes", "audio/wav")},
    )

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["transcript"]["text"] == "transcribed text"
    assert data["draft"]["text"] == "transcribed text"
    assert data["draft"]["source"] == "whisper"
    assert data["review_policy"] == "clipboard_review"


def test_b7_dictation_transcribe_requires_whisper(client, monkeypatch, tmp_path):
    from services import dictation, whisper_stt

    monkeypatch.setattr(dictation, "DICTATION_STATE_FILE", tmp_path / "dictation_state.json")
    monkeypatch.setattr(dictation, "DICTATION_DRAFTS_FILE", tmp_path / "dictation_drafts.json")
    monkeypatch.setattr(whisper_stt, "is_available", lambda: False)

    response = client.post(
        "/dictation/transcribe?language=de&target=clipboard",
        files={"audio": ("sample.wav", b"fake wav bytes", "audio/wav")},
    )

    assert response.status_code == 503
    assert response.json()["detail"]["review_policy"] == "manual transcript draft is still available through /dictation/drafts"
