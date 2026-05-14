from __future__ import annotations

from types import SimpleNamespace

from jarvis import desktop_app
from jarvis.desktop_app import DesktopAppConfig, is_port_open, parse_args


def test_desktop_app_config_builds_urls():
    config = DesktopAppConfig(host="127.0.0.1", port=8123, page="dictate.html")

    assert config.base_url == "http://127.0.0.1:8123"
    assert config.page_url == "http://127.0.0.1:8123/dictate.html"


def test_desktop_app_config_keeps_slash_page():
    config = DesktopAppConfig(page="/memory.html")

    assert config.page_url == "http://127.0.0.1:8000/memory.html"


def test_desktop_app_parse_args():
    config = parse_args(
        [
            "--port",
            "8123",
            "--page",
            "/diagnostics.html",
            "--browser",
            "--no-backend",
            "--timeout",
            "10",
        ]
    )

    assert config.port == 8123
    assert config.page == "/diagnostics.html"
    assert config.browser is True
    assert config.no_backend is True
    assert config.timeout_seconds == 10


def test_desktop_app_port_closed_on_unused_high_port():
    assert is_port_open("127.0.0.1", 9, timeout=0.1) is False


def test_desktop_app_http_get_success(monkeypatch):
    class FakeResponse:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, *_args):
            return False

        def read(self, _limit):
            return b"ready"

    monkeypatch.setattr(
        desktop_app.urllib.request, "urlopen", lambda *_args, **_kwargs: FakeResponse()
    )

    assert desktop_app.http_get("http://127.0.0.1:8000/health") == (True, "ready")


def test_desktop_app_http_get_failure(monkeypatch):
    def fail(*_args, **_kwargs):
        raise OSError("closed")

    monkeypatch.setattr(desktop_app.urllib.request, "urlopen", fail)

    ok, message = desktop_app.http_get("http://127.0.0.1:8000/health")

    assert ok is False
    assert "closed" in message


def test_desktop_app_wait_for_backend_uses_root_fallback(monkeypatch):
    calls = []

    def fake_http_get(url):
        calls.append(url)
        if url.endswith("/health"):
            return False, "missing"
        return True, "root ok"

    monkeypatch.setattr(desktop_app, "http_get", fake_http_get)

    ok, message = desktop_app.wait_for_backend(DesktopAppConfig(timeout_seconds=1))

    assert ok is True
    assert message == "root ok"
    assert calls == ["http://127.0.0.1:8000/health", "http://127.0.0.1:8000"]


def test_desktop_app_start_backend_skips_when_disabled():
    assert desktop_app.start_backend(DesktopAppConfig(no_backend=True)) is None


def test_desktop_app_start_backend_launches_process(monkeypatch):
    created = {}

    class FakePopen:
        def __init__(self, cmd, **kwargs):
            created["cmd"] = cmd
            created["kwargs"] = kwargs

    monkeypatch.setattr(desktop_app, "is_port_open", lambda *_args, **_kwargs: False)
    monkeypatch.setattr(desktop_app.subprocess, "Popen", FakePopen)

    process = desktop_app.start_backend(DesktopAppConfig(port=8123))

    assert isinstance(process, FakePopen)
    assert created["cmd"][-2:] == ["--port", "8123"]
    assert created["kwargs"]["text"] is True


def test_desktop_app_open_browser(monkeypatch):
    opened = []
    monkeypatch.setattr(desktop_app.webbrowser, "open", opened.append)

    desktop_app.open_browser(DesktopAppConfig(page="/diagnostics.html"))

    assert opened == ["http://127.0.0.1:8000/diagnostics.html"]


def test_desktop_app_open_webview_success(monkeypatch):
    calls = []
    fake_webview = SimpleNamespace(
        create_window=lambda *args, **kwargs: calls.append(("window", args, kwargs)),
        start=lambda **kwargs: calls.append(("start", kwargs)),
    )
    monkeypatch.setitem(desktop_app.sys.modules, "webview", fake_webview)

    assert desktop_app.open_webview(DesktopAppConfig(dev=True)) is True
    assert calls[0][0] == "window"
    assert calls[1] == ("start", {"debug": True})


def test_desktop_app_stop_backend_kills_after_signal_failure(monkeypatch):
    events = []

    class FakeProcess:
        def poll(self):
            return None

        def send_signal(self, _signal):
            events.append("signal")
            raise OSError("cannot signal")

        def kill(self):
            events.append("kill")

    monkeypatch.setattr(desktop_app.os, "name", "nt")

    desktop_app.stop_backend(FakeProcess())

    assert events == ["signal", "kill"]
