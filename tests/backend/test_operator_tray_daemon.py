from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_tray_status_endpoint_reports_controls(client, monkeypatch, tmp_path):
    from services import tray

    monkeypatch.setattr(tray, "TRAY_STATE_FILE", tmp_path / "tray_state.json")

    response = client.get("/tray/status")

    assert response.status_code == 200
    data = response.json()
    assert data["ok"] is True
    assert data["tray"]["mode"] == "idle"
    assert data["tray"]["mic"] == "off"
    assert data["controls"] == ["open", "mic_off", "pause_1h", "status", "exit"]


def test_tray_pause_and_mic_off_update_state(client, monkeypatch, tmp_path):
    from services import tray

    monkeypatch.setattr(tray, "TRAY_STATE_FILE", tmp_path / "tray_state.json")

    paused = client.post("/tray/pause", json={"minutes": 60})
    mic = client.post("/tray/mic-off")

    assert paused.status_code == 200
    assert paused.json()["tray"]["mode"] == "paused"
    assert paused.json()["tray"]["pause_minutes"] == 60
    assert mic.status_code == 200
    assert mic.json()["tray"]["mic"] == "off"


def test_tray_daemon_headless_status_cli_outputs_json(tmp_path):
    state_file = tmp_path / "tray_state.json"
    script = ROOT / "scripts" / "tray" / "JARVIS_TRAY.py"

    result = subprocess.run(
        [
            sys.executable,
            str(script),
            "--headless",
            "--status-once",
            "--state-file",
            str(state_file),
        ],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=10,
    )

    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["ok"] is True
    assert payload["tray"]["mode"] == "idle"
    assert state_file.exists()


def test_start_launcher_exposes_optional_tray_mode():
    bat = (ROOT / "START_JARVIS.bat").read_text(encoding="utf-8", errors="replace")
    ps1 = (ROOT / "scripts" / "dev" / "START_JARVIS.core.ps1").read_text(
        encoding="utf-8", errors="replace"
    )

    assert "--tray" in bat
    assert "[switch]$Tray" in ps1
    assert "JARVIS_TRAY.py" in ps1
    assert "-WindowStyle Hidden" in ps1
