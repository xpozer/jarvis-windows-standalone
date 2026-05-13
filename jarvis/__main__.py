"""CLI entrypoint for JARVIS Windows Standalone."""

from __future__ import annotations

import platform
import socket
import sys
import time
from os import getenv
from pathlib import Path

import typer
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from jarvis import __version__
from jarvis._ui import (
    GLYPH_DOT,
    GLYPH_OK,
    GLYPH_WARN,
    console,
    print_banner,
    print_subline,
)

app = typer.Typer(
    add_completion=False,
    help="JARVIS Windows Standalone · Local-First Operator Console",
    no_args_is_help=False,
    rich_markup_mode="rich",
)
quickcapture_cli = typer.Typer(
    add_completion=False,
    help="Local Quick Capture workflow.",
    invoke_without_command=True,
    rich_markup_mode="rich",
)


@app.callback(invoke_without_command=True)
def main(ctx: typer.Context) -> None:
    """Render the banner when no subcommand is given."""
    if ctx.invoked_subcommand is None:
        print_banner()
        print_subline(__version__)
        console.print(
            "   [j.muted]Available:[/] "
            "[j.cyan]version[/]  [j.cyan]status[/]  [j.cyan]banner[/]   "
            "[j.dim]· run with[/] [j.text]--help[/] [j.dim]for details[/]\n"
        )


@app.command("version")
def version() -> None:
    """Show the installed JARVIS version."""
    panel = Panel.fit(
        Text.from_markup(
            f"[j.cyan]J A R V I S[/]   [j.muted]·[/]   [j.text]B{__version__}[/]\n"
            f"[j.label]python[/]    [j.text]{platform.python_version()}[/]\n"
            f"[j.label]platform[/]  [j.text]{platform.system()} {platform.release()}[/]"
        ),
        border_style="j.cyan",
        padding=(1, 4),
    )
    console.print(panel)


def _port_open(host: str, port: int, timeout: float = 0.4) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


@app.command("status")
def status() -> None:
    """Local runtime status — package, runtime, ports, layout."""
    print_banner()
    print_subline(__version__)

    table = Table(
        show_header=True,
        header_style="j.hdr",
        border_style="j.dim",
        expand=False,
        padding=(0, 1),
    )
    table.add_column("", width=3, justify="center")
    table.add_column("Check", style="j.text", min_width=22)
    table.add_column("Detail", style="j.muted")

    # Package
    table.add_row(GLYPH_OK, "JARVIS package", f"B{__version__} · importable")

    # Python
    py_ok = sys.version_info >= (3, 11)
    table.add_row(
        GLYPH_OK if py_ok else GLYPH_WARN,
        "Python runtime",
        f"{platform.python_version()} ({sys.executable})",
    )

    # Platform
    is_windows = platform.system() == "Windows"
    table.add_row(
        GLYPH_OK if is_windows else GLYPH_WARN,
        "Operating system",
        f"{platform.system()} {platform.release()}",
    )

    # FastAPI backend reachable?
    api_up = _port_open("127.0.0.1", 8000)
    table.add_row(
        GLYPH_OK if api_up else GLYPH_WARN,
        "Backend :8000",
        "reachable" if api_up else "not running (start with [j.cyan]jarvis-api[/])",
    )

    # Repo layout markers
    cwd = Path.cwd()
    for label, rel in (
        ("Repo root", "pyproject.toml"),
        ("Frontend", "frontend"),
        ("Dashboard", "docs/index.html"),
    ):
        present = (cwd / rel).exists()
        table.add_row(
            GLYPH_OK if present else GLYPH_WARN,
            label,
            f"{rel} {'found' if present else 'not in cwd'}",
        )

    console.print(table)
    console.print()
    console.print(
        f"   {GLYPH_DOT} [j.label]hint[/] "
        "[j.muted]run[/] [j.cyan]jarvis-diagnose smoke[/] "
        "[j.muted]for the full diagnostic sweep[/]\n"
    )


@app.command("banner")
def banner() -> None:
    """Print the cyan boot banner only (useful for splash scripts)."""
    print_banner()
    print_subline(__version__)


def _quickcapture_store_path() -> Path | str:
    return getenv("JARVIS_QUICKCAPTURE_DB") or "local_data/quickcapture.sqlite3"


def _quickcapture_store():
    from backend.quickcapture import QuickCaptureStore

    return QuickCaptureStore(_quickcapture_store_path())


@quickcapture_cli.callback(invoke_without_command=True)
def quickcapture(
    ctx: typer.Context,
    status: bool = typer.Option(False, "--status", help="Show Quick Capture readiness."),
    hotkey: bool = typer.Option(False, "--hotkey", help="Start the global Quick Capture hotkey."),
    shortcut: str = typer.Option("<ctrl>+<shift>+<space>", "--shortcut", help="pynput hotkey."),
) -> None:
    """Start or inspect the local Quick Capture workflow."""
    if ctx.invoked_subcommand is not None:
        return

    from backend.quickcapture import QuickCaptureApp
    from backend.quickcapture.hotkey import HotkeyConfig

    store = _quickcapture_store()
    if status:
        voice_status = quickcapture_module_status()
        stats = store.stats()
        latest = stats.latest.text[:48] if stats.latest else "none"
        console.print(
            Panel.fit(
                Text.from_markup(
                    "[j.cyan]Quick Capture[/]\n"
                    f"[j.label]storage[/]  [j.text]{store.db_path}[/]\n"
                    f"[j.label]captures[/] [j.text]{stats.total} total, {stats.corrected} corrected[/]\n"
                    f"[j.label]latest[/]   [j.text]{latest}[/]\n"
                    f"[j.label]voice[/]    [j.text]{voice_status}[/]\n"
                    "[j.label]privacy[/]  [j.text]local-first, no cloud call by default[/]"
                ),
                border_style="j.cyan",
                padding=(1, 4),
            )
        )
        return

    quickcapture_app = QuickCaptureApp(store=store)
    if hotkey:
        quickcapture_app.start_hotkey_listener(HotkeyConfig(shortcut=shortcut))
        console.print(f"Quick Capture hotkey active: [j.cyan]{shortcut}[/]")
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            return

    quickcapture_app.open_popup()


@quickcapture_cli.command("reclassify")
def quickcapture_reclassify(capture_id: str, category: str) -> None:
    """Store a manual category correction for a local capture."""
    from backend.quickcapture import QuickCaptureApp

    updated = QuickCaptureApp(store=_quickcapture_store()).reclassify_capture(capture_id, category)
    corrected = updated.corrected_category.value if updated.corrected_category else ""
    console.print(f"Quick Capture {updated.id} reclassified as [j.cyan]{corrected}[/]")


@quickcapture_cli.command("review")
def quickcapture_review(
    limit: int = typer.Option(20, "--limit", min=1, max=200, help="Maximum open captures."),
    done: str | None = typer.Option(None, "--done", help="Mark a capture ID as reviewed."),
) -> None:
    """Show or update the local Quick Capture review queue."""
    store = _quickcapture_store()
    if done:
        reviewed = store.mark_reviewed(done)
        console.print(f"Quick Capture {reviewed.id} reviewed")
        return

    queue = store.review_queue(limit=limit)
    table = Table(
        title="Quick Capture Review Queue",
        show_header=True,
        header_style="j.hdr",
        border_style="j.dim",
    )
    table.add_column("ID", style="j.muted")
    table.add_column("Category", style="j.cyan")
    table.add_column("Text", style="j.text")
    for record in queue:
        table.add_row(record.id, record.category.value, record.text)
    console.print(table)


@quickcapture_cli.command("smoke")
def quickcapture_smoke(
    manual: bool = typer.Option(False, "--manual", help="Print manual Windows hotkey steps."),
) -> None:
    """Run local Quick Capture smoke checks without opening UI."""
    from backend.quickcapture.hotkey import HotkeyConfig, hotkey_dependency_status

    store = _quickcapture_store()
    stats = store.stats()
    voice_status = quickcapture_module_status()
    hotkey_status = hotkey_dependency_status()
    shortcut = HotkeyConfig().shortcut.replace("<ctrl>+<shift>+<space>", "Ctrl+Shift+Space")

    table = Table(
        title="Quick Capture Smoke",
        show_header=True,
        header_style="j.hdr",
        border_style="j.dim",
    )
    table.add_column("Check", style="j.text")
    table.add_column("Result", style="j.muted")
    table.add_row("storage", str(store.db_path))
    table.add_row("captures", f"{stats.total} total, {stats.corrected} corrected")
    table.add_row("review queue", f"{len(store.review_queue(limit=200))} open")
    table.add_row("hotkey dependency", hotkey_status.message)
    table.add_row("hotkey", f"configured: {shortcut}; not started in smoke")
    table.add_row("voice", voice_status)
    console.print(table)

    if manual:
        console.print(
            "\nWindows manual check:\n"
            "1. Run: jarvis quickcapture --hotkey\n"
            "2. Press Ctrl+Shift+Space from another app.\n"
            "3. Confirm the Quick Capture popup appears.\n"
            "4. Press Ctrl+M and confirm voice feedback appears before recording.\n"
            "5. Press Esc and stop the terminal with Ctrl+C."
        )


def quickcapture_module_status() -> str:
    """Return the optional Quick Capture voice status without starting capture."""
    from backend.quickcapture.voice_input import QuickCaptureVoiceInput

    status = QuickCaptureVoiceInput().status()
    state = "available" if status.available else "missing"
    opt_in = "enabled" if status.enabled else "opt-in off"
    return f"{state}, {opt_in}"


app.add_typer(quickcapture_cli, name="quickcapture")


if __name__ == "__main__":
    app()
