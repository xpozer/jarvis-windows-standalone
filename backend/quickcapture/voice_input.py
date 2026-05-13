# backend/quickcapture/voice_input.py
"""Vorbereitung fuer lokalen Voice Input im Quick Capture."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from backend.services import whisper_stt

Transcriber = Callable[[bytes, str | None], dict[str, Any]]
AvailabilityChecker = Callable[[], bool]


@dataclass(frozen=True)
class VoiceInputStatus:
    """Status des optionalen Voice Capture."""

    available: bool
    enabled: bool
    message: str
    provider: str = "faster-whisper-local"


class QuickCaptureVoiceInput:
    """Opt-in Voice Capture ueber lokalen Whisper Transcriber."""

    def __init__(
        self,
        transcriber: Transcriber = whisper_stt.transcribe,
        availability_checker: AvailabilityChecker = whisper_stt.is_available,
        enabled: bool = False,
    ) -> None:
        self.transcriber = transcriber
        self.availability_checker = availability_checker
        self.enabled = enabled

    def status(self) -> VoiceInputStatus:
        """Gibt den aktuellen Voice Input Status zurueck."""
        available = self.availability_checker()
        if not available:
            message = "Lokaler Whisper Transcriber ist nicht installiert."
        elif not self.enabled:
            message = "Voice Capture ist verfuegbar, aber opt-in deaktiviert."
        else:
            message = "Voice Capture ist fuer eine bewusste lokale Aufnahme bereit."
        return VoiceInputStatus(
            available=available,
            enabled=self.enabled,
            message=message,
        )

    def enable(self) -> None:
        """Aktiviert Voice Capture bewusst fuer diese App Instanz."""
        self.enabled = True

    def disable(self) -> None:
        """Deaktiviert Voice Capture wieder."""
        self.enabled = False

    def transcribe_audio(self, audio_bytes: bytes, language: str | None = "de") -> str:
        """Transkribiert einen bewusst uebergebenen Audio Blob lokal."""
        if not self.enabled:
            raise PermissionError("Quick Capture Voice ist opt-in und aktuell deaktiviert.")
        if not audio_bytes:
            raise ValueError("Audio Daten fehlen.")
        if not self.availability_checker():
            raise RuntimeError("Lokaler Whisper Transcriber ist nicht verfuegbar.")

        result = self.transcriber(audio_bytes, language)
        text = str(result.get("text", "")).strip()
        if not text:
            raise ValueError("Transkription hat keinen Text geliefert.")
        return text

    def capture_once(self) -> str:
        """Mikrofonaufnahme bleibt bis zum UI Feedback Schritt bewusst aus."""
        raise NotImplementedError("Mikrofon Capture folgt erst mit sichtbarem Opt-in UI Feedback.")
