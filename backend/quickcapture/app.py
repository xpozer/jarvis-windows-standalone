# backend/quickcapture/app.py
"""Bedienbarer Quick Capture Ablauf."""

from __future__ import annotations

import logging
from collections.abc import Callable

from .classifier import CaptureCategory, QuickCaptureClassifier
from .hotkey import HotkeyConfig, QuickCaptureHotkeyListener
from .persistence import CaptureRecord, QuickCaptureStore
from .popup import PopupResult, QuickCapturePopup
from .voice_input import QuickCaptureVoiceInput

LOGGER = logging.getLogger(__name__)
HotkeyListenerFactory = Callable[[Callable[[], None], HotkeyConfig], QuickCaptureHotkeyListener]


class QuickCaptureApp:
    """Verbindet Popup, Klassifikation und lokale Speicherung."""

    def __init__(
        self,
        classifier: QuickCaptureClassifier | None = None,
        store: QuickCaptureStore | None = None,
        hotkey_listener_factory: HotkeyListenerFactory = QuickCaptureHotkeyListener,
        voice_input: QuickCaptureVoiceInput | None = None,
    ) -> None:
        self.classifier = classifier or QuickCaptureClassifier()
        self.store = store or QuickCaptureStore()
        self.hotkey_listener_factory = hotkey_listener_factory
        self.voice_input = voice_input or QuickCaptureVoiceInput()
        self.popup: QuickCapturePopup | None = None
        self.hotkey_listener: QuickCaptureHotkeyListener | None = None

    def open_popup(self) -> None:
        """Oeffnet das Capture Popup und blockiert bis zum Schliessen."""
        self.popup = QuickCapturePopup(
            on_submit=self.save_capture,
            on_cancel=self.cancel_capture,
            on_voice_request=self.voice_feedback_message,
        )
        self.popup.show()

    def start_hotkey_listener(
        self, config: HotkeyConfig | None = None
    ) -> QuickCaptureHotkeyListener:
        """Startet den optionalen globalen Hotkey fuer Quick Capture."""
        if self.hotkey_listener and self.hotkey_listener.running:
            return self.hotkey_listener

        self.hotkey_listener = self.hotkey_listener_factory(
            self.open_popup,
            config or HotkeyConfig(),
        )
        self.hotkey_listener.start()
        return self.hotkey_listener

    def save_capture(self, result: PopupResult) -> None:
        """Klassifiziert und speichert eine Popup Eingabe."""
        classified = self.classifier.classify(
            result.text,
            force_plain_note=result.force_plain_note,
        )
        record = self.store.save(classified)
        LOGGER.info("Quick Capture gespeichert: %s -> %s", record.id, record.category.value)
        if self.popup:
            self.popup.flash_saved(record.category.value, record.target)

    def save_voice_capture(self, audio_bytes: bytes, language: str | None = "de") -> None:
        """Transkribiert bewusst uebergebenes Audio lokal und speichert es."""
        text = self.voice_input.transcribe_audio(audio_bytes, language=language)
        self.save_capture(PopupResult(text=text))

    def voice_feedback_message(self) -> str:
        """Formuliert sichtbares Voice Feedback, ohne Aufnahme zu starten."""
        status = self.voice_input.status()
        if not status.available:
            return f"Voice Capture nicht verfuegbar: {status.message}"
        if not status.enabled:
            return f"Voice Capture verfuegbar, aber opt-in aus: {status.message}"
        return f"Voice Capture bereit: {status.message}"

    def reclassify_capture(self, capture_id: str, category: str | CaptureCategory) -> CaptureRecord:
        """Speichert eine manuelle Kategorie Korrektur fuer einen Capture."""
        corrected_category = (
            category if isinstance(category, CaptureCategory) else CaptureCategory(category)
        )
        return self.store.reclassify(capture_id, corrected_category)

    def cancel_capture(self) -> None:
        """Behandelt bewusstes Abbrechen ohne Speicherung."""
        LOGGER.debug("Quick Capture abgebrochen")
