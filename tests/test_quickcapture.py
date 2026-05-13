# tests/test_quickcapture.py
"""Tests fuer Quick Capture Klassifikation, Workflow und lokale Speicherung."""

from backend.quickcapture.app import QuickCaptureApp
from backend.quickcapture.classifier import CaptureCategory, QuickCaptureClassifier
from backend.quickcapture.hotkey import HotkeyConfig, hotkey_dependency_status
from backend.quickcapture.persistence import QuickCaptureStore
from backend.quickcapture.popup import PopupResult, QuickCapturePopup
from backend.quickcapture.voice_input import QuickCaptureVoiceInput


def test_quickcapture_classifier_detects_reminder() -> None:
    classifier = QuickCaptureClassifier()

    result = classifier.classify("Morgen Herr Strompen wegen Angebot anrufen")

    assert result.category == CaptureCategory.REMINDER
    assert result.target == "reminders"
    assert result.confidence > 0.8


def test_quickcapture_classifier_detects_banf_preparation() -> None:
    classifier = QuickCaptureClassifier()

    result = classifier.classify("20 Stück Hager HNB160H beim Lieferanten anfragen")

    assert result.category == CaptureCategory.BANF
    assert result.target == "banf-drafts"


def test_quickcapture_classifier_detects_learning_question() -> None:
    classifier = QuickCaptureClassifier()

    result = classifier.classify("NTG Frage zu Spannungsfall nochmal lernen")

    assert result.category == CaptureCategory.LEARNING
    assert result.target == "tutor-inbox"


def test_quickcapture_store_roundtrip(tmp_path) -> None:
    classifier = QuickCaptureClassifier()
    store = QuickCaptureStore(tmp_path / "quickcapture.sqlite3")
    classified = classifier.classify("JARVIS Popup kleiner und schneller machen")

    saved = store.save(classified)
    records = store.list_recent(limit=10)

    assert saved.id
    assert saved.category == CaptureCategory.IDEA
    assert len(records) == 1
    assert records[0].text == "JARVIS Popup kleiner und schneller machen"
    assert records[0].target == "idea-journal"


def test_quickcapture_store_stats_empty(tmp_path) -> None:
    store = QuickCaptureStore(tmp_path / "quickcapture.sqlite3")

    stats = store.stats()

    assert stats.total == 0
    assert stats.corrected == 0
    assert stats.latest is None
    assert stats.by_category == {}


def test_quickcapture_store_stats_count_categories_and_latest(tmp_path) -> None:
    store = QuickCaptureStore(tmp_path / "quickcapture.sqlite3")
    classifier = QuickCaptureClassifier()
    first = store.save(classifier.classify("JARVIS Popup kleiner machen"))
    second = store.save(classifier.classify("Morgen Angebot pruefen"))

    store.reclassify(first.id, CaptureCategory.TASK)
    stats = store.stats()

    assert stats.total == 2
    assert stats.corrected == 1
    assert stats.latest is not None
    assert stats.latest.id == second.id
    assert stats.by_category[CaptureCategory.IDEA] == 1
    assert stats.by_category[CaptureCategory.REMINDER] == 1


def test_quickcapture_review_queue_lists_unreviewed_items(tmp_path) -> None:
    store = QuickCaptureStore(tmp_path / "quickcapture.sqlite3")
    classifier = QuickCaptureClassifier()
    first = store.save(classifier.classify("JARVIS Popup kleiner machen"))
    second = store.save(classifier.classify("Morgen Angebot pruefen"))

    store.mark_reviewed(first.id)
    queue = store.review_queue(limit=10)

    assert [record.id for record in queue] == [second.id]
    assert queue[0].reviewed_at is None


def test_quickcapture_mark_reviewed_returns_updated_record(tmp_path) -> None:
    store = QuickCaptureStore(tmp_path / "quickcapture.sqlite3")
    saved = store.save(QuickCaptureClassifier().classify("Morgen Angebot pruefen"))

    reviewed = store.mark_reviewed(saved.id)

    assert reviewed.id == saved.id
    assert reviewed.reviewed_at
    assert store.review_queue(limit=10) == []


def test_quickcapture_reclassify_keeps_negative_sample(tmp_path) -> None:
    store = QuickCaptureStore(tmp_path / "quickcapture.sqlite3")
    classified = QuickCaptureClassifier().classify("Später Kabelangebot prüfen")
    saved = store.save(classified)

    updated = store.reclassify(saved.id, CaptureCategory.TASK)
    records = store.list_recent(limit=10)

    assert updated.corrected_category == CaptureCategory.TASK
    assert records[0].category == CaptureCategory.REMINDER
    assert records[0].corrected_category == CaptureCategory.TASK


def test_quickcapture_reclassify_unknown_id_fails(tmp_path) -> None:
    store = QuickCaptureStore(tmp_path / "quickcapture.sqlite3")

    try:
        store.reclassify("missing-id", CaptureCategory.TASK)
    except KeyError as exc:
        assert "missing-id" in str(exc)
    else:
        raise AssertionError("Unknown captures must not be silently reclassified")


def test_quickcapture_app_saves_classified_popup_input(tmp_path) -> None:
    store = QuickCaptureStore(tmp_path / "quickcapture.sqlite3")
    app = QuickCaptureApp(store=store)

    app.save_capture(PopupResult(text="Morgen BANF fuer Hager Material vorbereiten"))
    records = store.list_recent(limit=10)

    assert len(records) == 1
    assert records[0].category == CaptureCategory.REMINDER
    assert records[0].target == "reminders"


def test_quickcapture_app_force_plain_note(tmp_path) -> None:
    store = QuickCaptureStore(tmp_path / "quickcapture.sqlite3")
    app = QuickCaptureApp(store=store)

    app.save_capture(
        PopupResult(text="Morgen BANF fuer Hager Material vorbereiten", force_plain_note=True)
    )
    records = store.list_recent(limit=10)

    assert len(records) == 1
    assert records[0].category == CaptureCategory.NOTE
    assert records[0].target == "quick-notes"


def test_quickcapture_app_starts_hotkey_listener(tmp_path) -> None:
    started: list[HotkeyConfig] = []

    class FakeHotkeyListener:
        def __init__(self, on_activate, config: HotkeyConfig) -> None:
            self.on_activate = on_activate
            self.config = config

        @property
        def running(self) -> bool:
            return False

        def start(self) -> None:
            started.append(self.config)

    app = QuickCaptureApp(
        store=QuickCaptureStore(tmp_path / "quickcapture.sqlite3"),
        hotkey_listener_factory=FakeHotkeyListener,
    )

    listener = app.start_hotkey_listener(HotkeyConfig(shortcut="<ctrl>+<alt>+j"))

    assert listener.config.shortcut == "<ctrl>+<alt>+j"
    assert started == [HotkeyConfig(shortcut="<ctrl>+<alt>+j")]


def test_quickcapture_hotkey_dependency_status_reports_missing_importer() -> None:
    status = hotkey_dependency_status(importer=lambda _name: None)

    assert status.available is False
    assert "pynput" in status.message


def test_quickcapture_app_voice_feedback_explains_opt_in(tmp_path) -> None:
    voice_input = QuickCaptureVoiceInput(
        transcriber=lambda _audio, _language: {"text": "Notiz aus Sprache"},
        availability_checker=lambda: True,
    )
    app = QuickCaptureApp(
        store=QuickCaptureStore(tmp_path / "quickcapture.sqlite3"),
        voice_input=voice_input,
    )

    feedback = app.voice_feedback_message()

    assert "Voice Capture" in feedback
    assert "opt-in" in feedback


def test_quickcapture_popup_can_show_voice_feedback() -> None:
    popup = QuickCapturePopup(
        on_submit=lambda _result: None,
        on_voice_request=lambda: "Voice Capture ist opt-in bereit.",
    )
    shown: list[str] = []
    popup._show_status = shown.append

    result = popup.request_voice_feedback()

    assert result == "break"
    assert shown == ["Voice Capture ist opt-in bereit."]


def test_quickcapture_voice_input_requires_explicit_enable() -> None:
    voice_input = QuickCaptureVoiceInput(
        transcriber=lambda _audio, _language: {"text": "Notiz aus Sprache"},
        availability_checker=lambda: True,
    )

    status = voice_input.status()

    assert status.available is True
    assert status.enabled is False
    try:
        voice_input.transcribe_audio(b"fake-wav")
    except PermissionError as exc:
        assert "opt-in" in str(exc)
    else:
        raise AssertionError("Voice Capture must require explicit opt-in")


def test_quickcapture_voice_input_transcribes_audio_when_enabled() -> None:
    voice_input = QuickCaptureVoiceInput(
        transcriber=lambda audio, language: {
            "text": f"  {language}:{audio.decode('utf-8')}  ",
        },
        availability_checker=lambda: True,
    )
    voice_input.enable()

    text = voice_input.transcribe_audio(b"Sprach Notiz", language="de")

    assert text == "de:Sprach Notiz"


def test_quickcapture_app_saves_voice_capture_as_local_capture(tmp_path) -> None:
    store = QuickCaptureStore(tmp_path / "quickcapture.sqlite3")
    voice_input = QuickCaptureVoiceInput(
        transcriber=lambda _audio, _language: {"text": "Morgen Material bestellen"},
        availability_checker=lambda: True,
        enabled=True,
    )
    app = QuickCaptureApp(store=store, voice_input=voice_input)

    app.save_voice_capture(b"fake-audio")
    records = store.list_recent(limit=10)

    assert len(records) == 1
    assert records[0].text == "Morgen Material bestellen"
    assert records[0].category == CaptureCategory.REMINDER


def test_quickcapture_app_reclassifies_capture(tmp_path) -> None:
    store = QuickCaptureStore(tmp_path / "quickcapture.sqlite3")
    app = QuickCaptureApp(store=store)
    saved = store.save(QuickCaptureClassifier().classify("Morgen Angebot pruefen"))

    updated = app.reclassify_capture(saved.id, "task")

    assert updated.category == CaptureCategory.REMINDER
    assert updated.corrected_category == CaptureCategory.TASK
