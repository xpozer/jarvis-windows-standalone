from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def read_frontend(path: str) -> str:
    return (ROOT / "frontend" / "src" / path).read_text(encoding="utf-8")


def test_o3_ambient_hook_is_default_off_and_persistent():
    source = read_frontend("hooks/useWakeWord.ts")

    assert 'STORAGE_KEY = "jarvis.ambientListening"' in source
    assert 'window.localStorage.getItem(STORAGE_KEY) === "1"' in source
    assert "enabled: false" not in source
    assert "Ambient Listening ist deaktiviert" in source


def test_o3_settings_modal_exposes_ambient_controls():
    source = read_frontend("components/SettingsModal.tsx")

    assert "Ambient Listening" in source
    assert "MIC LIVE" in source
    assert "Kill-Switch" in source
    assert "wakeWord.setEnabled(false)" in source


def test_o3_iron_shell_wires_ambient_to_indicator_orb_and_audit():
    source = read_frontend("components/IronManShell.tsx")

    assert "useWakeWord" in source
    assert "ambient-toggle" in source
    assert "/audit/log" in source
    assert "ambient.enabled" in source
    assert 'ambient.status === "armed"' in source
    assert "Ambient Listening abschalten" in source
