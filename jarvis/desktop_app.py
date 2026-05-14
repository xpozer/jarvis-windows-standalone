from __future__ import annotations

import argparse
import os
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8000
DEFAULT_PAGE = "/first-run.html"
DEFAULT_TIMEOUT_SECONDS = 45


@dataclass
class DesktopAppConfig:
    host: str = DEFAULT_HOST
    port: int = DEFAULT_PORT
    page: str = DEFAULT_PAGE
    timeout_seconds: int = DEFAULT_TIMEOUT_SECONDS
    no_backend: bool = False
    browser: bool = False
    dev: bool = False

    @property
    def base_url(self) -> str:
        return f"http://{self.host}:{self.port}"

    @property
    def page_url(self) -> str:
        page = self.page if self.page.startswith("/") else f"/{self.page}"
        return f"{self.base_url}{page}"


def is_port_open(host: str, port: int, timeout: float = 1.0) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def http_get(url: str, timeout: float = 2.0) -> tuple[bool, str]:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            body = response.read(512).decode("utf-8", errors="replace")
            return 200 <= response.status < 500, body
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return False, str(exc)


def project_root() -> Path:
    return Path(__file__).resolve().parents[1]


def start_backend(config: DesktopAppConfig) -> subprocess.Popen[str] | None:
    if config.no_backend:
        return None
    if is_port_open(config.host, config.port):
        return None

    env = os.environ.copy()
    env.setdefault("PYTHONUNBUFFERED", "1")
    cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "backend.main:app",
        "--host",
        config.host,
        "--port",
        str(config.port),
    ]
    creationflags = 0
    if os.name == "nt":
        creationflags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)

    return subprocess.Popen(
        cmd,
        cwd=str(project_root()),
        env=env,
        stdout=subprocess.PIPE if not config.dev else None,
        stderr=subprocess.STDOUT if not config.dev else None,
        text=True,
        creationflags=creationflags,
    )


def wait_for_backend(config: DesktopAppConfig) -> tuple[bool, str]:
    deadline = time.time() + max(5, config.timeout_seconds)
    health_url = f"{config.base_url}/health"
    root_url = config.base_url
    last_message = "backend not checked yet"
    while time.time() < deadline:
        ok, message = http_get(health_url)
        if ok:
            return True, message
        last_message = message
        ok, message = http_get(root_url)
        if ok:
            return True, message
        last_message = message
        time.sleep(1)
    return False, last_message


def open_browser(config: DesktopAppConfig) -> None:
    webbrowser.open(config.page_url)


def open_webview(config: DesktopAppConfig) -> bool:
    try:
        import webview  # type: ignore
    except Exception:
        return False

    try:
        webview.create_window(
            "JARVIS",
            config.page_url,
            width=1280,
            height=860,
            min_size=(980, 640),
            confirm_close=True,
        )
        webview.start(debug=config.dev)
        return True
    except Exception:
        return False


def stop_backend(process: subprocess.Popen[str] | None) -> None:
    if not process or process.poll() is not None:
        return
    try:
        if os.name == "nt":
            process.send_signal(signal.CTRL_BREAK_EVENT)  # type: ignore[attr-defined]
        else:
            process.terminate()
        process.wait(timeout=8)
    except Exception:
        with suppress(Exception):
            process.kill()


def parse_args(argv: list[str] | None = None) -> DesktopAppConfig:
    parser = argparse.ArgumentParser(description="Launch JARVIS as a local desktop app wrapper.")
    parser.add_argument("--host", default=DEFAULT_HOST)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--page", default=DEFAULT_PAGE)
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_SECONDS)
    parser.add_argument(
        "--no-backend", action="store_true", help="Do not start backend automatically."
    )
    parser.add_argument(
        "--browser", action="store_true", help="Force browser fallback instead of pywebview."
    )
    parser.add_argument(
        "--dev", action="store_true", help="Show backend logs and enable webview debug mode."
    )
    ns = parser.parse_args(argv)
    return DesktopAppConfig(
        host=ns.host,
        port=ns.port,
        page=ns.page,
        timeout_seconds=ns.timeout,
        no_backend=ns.no_backend,
        browser=ns.browser,
        dev=ns.dev,
    )


def main(argv: list[str] | None = None) -> int:
    config = parse_args(argv)
    backend_process: subprocess.Popen[str] | None = None
    try:
        backend_process = start_backend(config)
        ok, message = wait_for_backend(config)
        if not ok:
            print("JARVIS backend did not become ready.", file=sys.stderr)
            print(message, file=sys.stderr)
            return 2

        if config.browser:
            open_browser(config)
            return 0

        if not open_webview(config):
            open_browser(config)
            print("pywebview is not available. Opened JARVIS in the default browser instead.")
        return 0
    finally:
        if backend_process is not None:
            stop_backend(backend_process)


if __name__ == "__main__":
    raise SystemExit(main())
