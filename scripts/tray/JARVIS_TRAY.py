from __future__ import annotations

import argparse
import json
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
BACKEND = ROOT / "backend"
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

from services import tray  # noqa: E402


def backend_get(path: str, base_url: str) -> dict:
    url = base_url.rstrip("/") + path
    try:
        with urllib.request.urlopen(url, timeout=1.0) as response:
            return json.loads(response.read().decode("utf-8", errors="replace"))
    except (OSError, urllib.error.URLError, json.JSONDecodeError) as exc:
        return {"ok": False, "error": str(exc), "url": url}


def backend_post(path: str, base_url: str, payload: dict | None = None) -> dict:
    url = base_url.rstrip("/") + path
    data = json.dumps(payload or {}, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=1.0) as response:
            return json.loads(response.read().decode("utf-8", errors="replace"))
    except (OSError, urllib.error.URLError, json.JSONDecodeError) as exc:
        return {"ok": False, "error": str(exc), "url": url}


def _get_clipboard_text() -> str | None:
    import ctypes
    import ctypes.wintypes

    try:
        if not ctypes.windll.user32.OpenClipboard(0):
            return None
        CF_UNICODETEXT = 13
        handle = ctypes.windll.user32.GetClipboardData(CF_UNICODETEXT)
        if not handle:
            ctypes.windll.user32.CloseClipboard()
            return None
        ptr = ctypes.windll.kernel32.GlobalLock(handle)
        if not ptr:
            ctypes.windll.user32.CloseClipboard()
            return None
        text = ctypes.wstring_at(ptr)
        ctypes.windll.kernel32.GlobalUnlock(handle)
        ctypes.windll.user32.CloseClipboard()
        return text
    except Exception:
        return None


def _clipboard_monitor(icon, base_url: str) -> None:
    last = ""
    while True:
        time.sleep(2)
        text = _get_clipboard_text()
        if not text or len(text.strip()) < 15 or text == last:
            continue
        last = text
        snippet = text[:80].replace("\n", " ").strip()
        result = backend_post("/capture/", base_url, {"text": text})
        if result.get("ok") is not False:
            try:
                icon.notify(f"Gespeichert: {snippet}", "JARVIS")
            except Exception:
                pass


def status_payload(base_url: str) -> dict:
    remote = backend_get("/tray/status", base_url)
    if remote.get("ok"):
        return remote
    return tray.status()


def run_headless(args: argparse.Namespace) -> int:
    if args.state_file:
        tray.state_file(args.state_file)
    if args.pause_minutes:
        payload = backend_post("/tray/pause", args.base_url, {"minutes": args.pause_minutes})
        if not payload.get("ok"):
            payload = tray.pause(args.pause_minutes)
        print(json.dumps(payload, ensure_ascii=False))
        return 0
    if args.mic_off:
        payload = backend_post("/tray/mic-off", args.base_url, {})
        if not payload.get("ok"):
            payload = tray.mic_off()
        print(json.dumps(payload, ensure_ascii=False))
        return 0
    if args.status_once:
        payload = status_payload(args.base_url)
        tray.write_state(payload.get("tray") or tray.read_state())
        print(json.dumps(payload, ensure_ascii=False))
        return 0
    while True:
        payload = status_payload(args.base_url)
        tray.write_state(payload.get("tray") or tray.read_state())
        print(json.dumps(payload, ensure_ascii=False), flush=True)
        time.sleep(max(2, args.interval))


def run_tray(args: argparse.Namespace) -> int:
    if args.state_file:
        tray.state_file(args.state_file)
    try:
        import pystray  # type: ignore
        from PIL import Image, ImageDraw  # type: ignore
    except Exception:
        return run_headless(args)

    def make_image():
        image = Image.new("RGBA", (64, 64), (0, 18, 32, 255))
        draw = ImageDraw.Draw(image)
        draw.ellipse((10, 10, 54, 54), outline=(0, 212, 255, 255), width=4)
        draw.ellipse((27, 27, 37, 37), fill=(0, 255, 136, 255))
        return image

    def open_ui(icon, item):
        tray.open_jarvis(args.base_url)

    def mic_off(icon, item):
        backend_post("/tray/mic-off", args.base_url, {})

    def pause(icon, item):
        backend_post("/tray/pause", args.base_url, {"minutes": 60})

    def quit_icon(icon, item):
        icon.stop()

    menu = pystray.Menu(
        pystray.MenuItem("JARVIS oeffnen", open_ui),
        pystray.MenuItem("Mic Off", mic_off),
        pystray.MenuItem("Pause 1h", pause),
        pystray.MenuItem("Exit", quit_icon),
    )
    icon = pystray.Icon("JARVIS", make_image(), "JARVIS", menu)
    monitor = threading.Thread(target=_clipboard_monitor, args=(icon, args.base_url), daemon=True)
    monitor.start()
    icon.run()
    return 0


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="JARVIS Tray Daemon")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--state-file", default="")
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--status-once", action="store_true")
    parser.add_argument("--mic-off", action="store_true")
    parser.add_argument("--pause-minutes", type=int, default=0)
    parser.add_argument("--interval", type=int, default=10)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    if args.headless or args.status_once or args.mic_off or args.pause_minutes:
        return run_headless(args)
    return run_tray(args)


if __name__ == "__main__":
    raise SystemExit(main())
