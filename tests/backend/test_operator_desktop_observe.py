"""W3 Desktop Observe — API Tests."""

from __future__ import annotations

MOCK_WINDOWS = [
    {"hwnd": 1, "title": "Notepad", "pid": 1234, "process": "notepad.exe"},
    {"hwnd": 2, "title": "Explorer", "pid": 5678, "process": "explorer.exe"},
]
MOCK_ACTIVE = {"hwnd": 1, "title": "Notepad", "pid": 1234, "process": "notepad.exe"}
MOCK_META = {
    "screen_width": 1920,
    "screen_height": 1080,
    "timestamp": "2026-05-09T00:00:00+00:00",
    "note": "Kein Screenshot-Inhalt.",
}


def test_list_windows(client, monkeypatch):
    from services import desktop_observe

    monkeypatch.setattr(desktop_observe, "list_windows", lambda limit=50: MOCK_WINDOWS)
    res = client.get("/desktop/windows")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["count"] == 2
    assert len(data["windows"]) == 2


def test_active_window(client, monkeypatch):
    from services import desktop_observe

    monkeypatch.setattr(desktop_observe, "active_window", lambda: MOCK_ACTIVE)
    res = client.get("/desktop/active-window")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["window"]["title"] == "Notepad"


def test_screenshot_meta(client, monkeypatch):
    from services import desktop_observe

    monkeypatch.setattr(desktop_observe, "screenshot_meta", lambda: MOCK_META)
    res = client.get("/desktop/screenshot-meta")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["meta"]["screen_width"] == 1920
    assert data["meta"]["screen_height"] == 1080


def test_desktop_status(client):
    res = client.get("/desktop/status")
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
    assert data["observe"] is True


def test_tool_engine_list_windows(client, monkeypatch):
    from services import desktop_observe

    monkeypatch.setattr(desktop_observe, "list_windows", lambda limit=50: MOCK_WINDOWS)
    res = client.post("/tools/run", json={"tool": "desktop.list_windows", "args": {}})
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True


def test_tool_engine_active_window(client, monkeypatch):
    from services import desktop_observe

    monkeypatch.setattr(desktop_observe, "active_window", lambda: MOCK_ACTIVE)
    res = client.post("/tools/run", json={"tool": "desktop.active_window", "args": {}})
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True


def test_tool_engine_screenshot_meta(client, monkeypatch):
    from services import desktop_observe

    monkeypatch.setattr(desktop_observe, "screenshot_meta", lambda: MOCK_META)
    res = client.post("/tools/run", json={"tool": "desktop.screenshot_meta", "args": {}})
    assert res.status_code == 200
    data = res.json()
    assert data["ok"] is True
