"""Smoke tests for the rich-styled JARVIS CLIs."""

from __future__ import annotations

import tomllib
from pathlib import Path

from typer.testing import CliRunner

from jarvis import __version__
from jarvis.__main__ import app as main_app
from jarvis.diagcenter.cli import app as diag_app

runner = CliRunner()


# ----- jarvis ----------------------------------------------------------------


def test_jarvis_no_args_renders_banner() -> None:
    result = runner.invoke(main_app, [])
    assert result.exit_code == 0
    assert "JARVIS" in result.output or "J A R V I S" in result.output


def test_jarvis_version_command() -> None:
    result = runner.invoke(main_app, ["version"])
    assert result.exit_code == 0
    assert __version__ in result.output


def test_jarvis_status_runs() -> None:
    result = runner.invoke(main_app, ["status"])
    assert result.exit_code == 0
    assert "Python runtime" in result.output
    assert "Backend :8000" in result.output


def test_jarvis_banner_command() -> None:
    result = runner.invoke(main_app, ["banner"])
    assert result.exit_code == 0
    assert "Local-First" in result.output


def test_jarvis_quickcapture_status_command() -> None:
    result = runner.invoke(main_app, ["quickcapture", "--status"])
    assert result.exit_code == 0
    assert "Quick Capture" in result.output
    assert "local_data" in result.output
    assert "voice" in result.output.lower()


def test_jarvis_quickcapture_status_shows_local_capture_stats(tmp_path, monkeypatch) -> None:
    from backend.quickcapture.classifier import QuickCaptureClassifier
    from backend.quickcapture.persistence import QuickCaptureStore

    db_path = tmp_path / "quickcapture.sqlite3"
    monkeypatch.setenv("JARVIS_QUICKCAPTURE_DB", str(db_path))
    store = QuickCaptureStore(db_path)
    store.save(QuickCaptureClassifier().classify("Morgen Angebot pruefen"))

    result = runner.invoke(main_app, ["quickcapture", "--status"])

    assert result.exit_code == 0
    assert "captures" in result.output.lower()
    assert "1" in result.output
    assert "latest" in result.output.lower()


def test_jarvis_quickcapture_reclassify_command(tmp_path, monkeypatch) -> None:
    from backend.quickcapture.classifier import CaptureCategory, QuickCaptureClassifier
    from backend.quickcapture.persistence import QuickCaptureStore

    db_path = tmp_path / "quickcapture.sqlite3"
    monkeypatch.setenv("JARVIS_QUICKCAPTURE_DB", str(db_path))
    store = QuickCaptureStore(db_path)
    saved = store.save(QuickCaptureClassifier().classify("Morgen Angebot pruefen"))

    result = runner.invoke(main_app, ["quickcapture", "reclassify", saved.id, "task"])

    assert result.exit_code == 0
    assert saved.id in result.output
    assert store.get(saved.id).corrected_category == CaptureCategory.TASK


def test_jarvis_quickcapture_review_command_lists_open_items(tmp_path, monkeypatch) -> None:
    from backend.quickcapture.classifier import QuickCaptureClassifier
    from backend.quickcapture.persistence import QuickCaptureStore

    db_path = tmp_path / "quickcapture.sqlite3"
    monkeypatch.setenv("JARVIS_QUICKCAPTURE_DB", str(db_path))
    store = QuickCaptureStore(db_path)
    saved = store.save(QuickCaptureClassifier().classify("Morgen Angebot pruefen"))

    result = runner.invoke(main_app, ["quickcapture", "review", "--limit", "5"])

    assert result.exit_code == 0
    assert "Review Queue" in result.output
    assert saved.id in result.output
    assert "Morgen Angebot pruefen" in result.output


def test_jarvis_quickcapture_review_done_marks_item(tmp_path, monkeypatch) -> None:
    from backend.quickcapture.classifier import QuickCaptureClassifier
    from backend.quickcapture.persistence import QuickCaptureStore

    db_path = tmp_path / "quickcapture.sqlite3"
    monkeypatch.setenv("JARVIS_QUICKCAPTURE_DB", str(db_path))
    store = QuickCaptureStore(db_path)
    saved = store.save(QuickCaptureClassifier().classify("Morgen Angebot pruefen"))

    result = runner.invoke(main_app, ["quickcapture", "review", "--done", saved.id])

    assert result.exit_code == 0
    assert "reviewed" in result.output.lower()
    assert store.get(saved.id).reviewed_at


def test_jarvis_quickcapture_smoke_command_reports_local_checks(tmp_path, monkeypatch) -> None:
    db_path = tmp_path / "quickcapture.sqlite3"
    monkeypatch.setenv("JARVIS_QUICKCAPTURE_DB", str(db_path))

    result = runner.invoke(main_app, ["quickcapture", "smoke"])

    assert result.exit_code == 0
    assert "Quick Capture Smoke" in result.output
    assert "storage" in result.output.lower()
    assert "hotkey" in result.output.lower()
    assert "dependency" in result.output.lower()
    assert "voice" in result.output.lower()


def test_jarvis_quickcapture_smoke_manual_prints_windows_steps() -> None:
    result = runner.invoke(main_app, ["quickcapture", "smoke", "--manual"])

    assert result.exit_code == 0
    assert "Windows manual check" in result.output
    assert "jarvis quickcapture --hotkey" in result.output
    assert "Ctrl+Shift+Space" in result.output


def test_packaging_includes_backend_modules() -> None:
    config = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))
    includes = config["tool"]["setuptools"]["packages"]["find"]["include"]
    assert "backend*" in includes


def test_quickcapture_optional_dependency_declares_pynput() -> None:
    config = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))
    dependencies = config["project"]["optional-dependencies"]["quickcapture"]
    assert "pynput==1.7.7" in dependencies


# ----- jarvis-diagnose -------------------------------------------------------


def test_diagnose_smoke_quiet_exits_zero_or_warn() -> None:
    """Smoke check should not crash; warnings are allowed but no Python errors."""
    result = runner.invoke(diag_app, ["smoke", "--quiet"])
    # In any sane local checkout we expect 0 (warnings still exit 0,
    # only outright failures exit 1).
    assert result.exit_code in (0, 1)
    assert result.exception is None or isinstance(result.exception, SystemExit)


def test_diagnose_smoke_full_renders_summary() -> None:
    result = runner.invoke(diag_app, ["smoke"])
    assert result.exit_code in (0, 1)
    assert "Python runtime" in result.output
    assert "Voice" in result.output
