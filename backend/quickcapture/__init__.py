"""Quick Capture fuer reibungsarme Erfassung aus Windows Anwendungen."""

from .app import QuickCaptureApp
from .classifier import CaptureCategory, ClassifiedCapture, QuickCaptureClassifier
from .hotkey import HotkeyDependencyStatus, hotkey_dependency_status
from .persistence import CaptureRecord, CaptureStats, QuickCaptureStore

__all__ = [
    "QuickCaptureApp",
    "CaptureCategory",
    "ClassifiedCapture",
    "QuickCaptureClassifier",
    "HotkeyDependencyStatus",
    "hotkey_dependency_status",
    "CaptureRecord",
    "CaptureStats",
    "QuickCaptureStore",
]
