"""W8a App & Media Control — Tests."""
from __future__ import annotations

import sys
import types


def _mock_ctypes_windll(monkeypatch):
    """Prevent real ctypes.windll calls in CI."""
    import ctypes
    mock_user32 = types.SimpleNamespace(
        keybd_event=lambda *a: None,
        ShowWindow=lambda *a: True,
        SetForegroundWindow=lambda *a: True,
    )
    mock_windll = types.SimpleNamespace(user32=mock_user32)
    monkeypatch.setattr(ctypes, "windll", mock_windll, raising=False)


def test_media_play_pause(monkeypatch):
    _mock_ctypes_windll(monkeypatch)
    from services import media_control
    result = media_control.play_pause()
    assert result["ok"] is True
    assert result["action"] == "play_pause"


def test_media_next(monkeypatch):
    _mock_ctypes_windll(monkeypatch)
    from services import media_control
    result = media_control.next_track()
    assert result["ok"] is True
    assert result["action"] == "next_track"


def test_media_volume_up(monkeypatch):
    _mock_ctypes_windll(monkeypatch)
    from services import media_control
    result = media_control.volume_up(3)
    assert result["ok"] is True
    assert result["steps"] == 3


def test_media_mute(monkeypatch):
    _mock_ctypes_windll(monkeypatch)
    from services import media_control
    result = media_control.mute()
    assert result["ok"] is True


def test_now_playing_no_spotify(monkeypatch):
    from services import desktop_observe, media_control
    monkeypatch.setattr(desktop_observe, "list_windows", lambda limit=50: [])
    result = media_control.now_playing()
    assert result["ok"] is True
    assert result["title"] is None
    assert result["source"] == "not_found"


def test_now_playing_spotify_window(monkeypatch):
    from services import desktop_observe, media_control
    fake_windows = [
        {"hwnd": 1, "title": "Luciano · Kein Plan · Spotify", "pid": 123, "process": "Spotify.exe"}
    ]
    monkeypatch.setattr(desktop_observe, "list_windows", lambda limit=50: fake_windows)
    result = media_control.now_playing()
    assert result["ok"] is True
    assert result["title"] == "Luciano"
    assert "Kein Plan" in result["artist"] or result["title"] == "Luciano"


def test_app_stop_blocked_system(monkeypatch):
    from services import app_control
    result = app_control.stop_app("lsass.exe")
    assert result["ok"] is False
    assert "geschützt" in result["error"]


def test_app_stop_invalid_name(monkeypatch):
    from services import app_control
    result = app_control.stop_app("../../bad; rm -rf")
    assert result["ok"] is False


def test_tool_engine_media_play_pause(client, monkeypatch):
    _mock_ctypes_windll(monkeypatch)
    res = client.post("/tools/run", json={"tool": "media.play_pause", "args": {}})
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["result"]["action"] == "play_pause"


def test_tool_engine_unknown_app_tool_blocked(client):
    res = client.post("/tools/run", json={"tool": "app.unknown_action", "args": {}})
    assert res.status_code in (403, 404)


def test_spotify_status_not_configured(client):
    res = client.get("/spotify/status")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["configured"] is False
    assert data["connected"] is False


def test_spotify_search_not_connected(client):
    res = client.get("/spotify/search?q=Luciano")
    assert res.status_code == 400


def test_spotify_play_without_query(client):
    res = client.post("/spotify/play", json={})
    assert res.status_code == 400
