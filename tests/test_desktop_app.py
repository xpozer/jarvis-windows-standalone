from __future__ import annotations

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
