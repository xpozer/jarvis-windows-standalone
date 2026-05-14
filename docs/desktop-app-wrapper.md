# JARVIS Desktop App Wrapper

This document describes the first JARVIS Desktop App Wrapper.

## Goal

JARVIS should feel like a normal Windows application without throwing away the existing HTML, TypeScript and FastAPI architecture.

The wrapper keeps the current stack:

```text
Python FastAPI backend
HTML / TypeScript frontend
local browser-compatible UI
```

and adds a desktop entrypoint:

```text
JARVIS App
```

## What This Adds

| Item | Purpose |
|---|---|
| `jarvis/desktop_app.py` | Python launcher for backend + desktop window |
| `START_JARVIS_APP.bat` | Windows user entrypoint |
| `jarvis-app` | Python console script entrypoint |
| `scripts/build/JARVIS_DESKTOP_APP.spec` | PyInstaller build template |
| `desktop` optional dependency | `pywebview` and `pyinstaller` |

## User Experience

The desired user experience is:

```text
Double click START_JARVIS_APP.bat
JARVIS backend starts automatically
JARVIS opens as an app window if pywebview is available
Fallback opens the default browser if pywebview is missing
```

## Run Locally

From repository root:

```powershell
START_JARVIS_APP.bat
```

Or:

```powershell
python -m jarvis.desktop_app
```

Or after editable install:

```powershell
jarvis-app
```

## Optional Desktop Dependencies

Install desktop extras:

```powershell
pip install -e .[desktop]
```

This installs:

```text
pywebview
pyinstaller
```

If `pywebview` is missing, JARVIS opens in the default browser instead.

## Useful Arguments

```powershell
python -m jarvis.desktop_app --page /dictate.html
python -m jarvis.desktop_app --page /memory.html
python -m jarvis.desktop_app --browser
python -m jarvis.desktop_app --no-backend
python -m jarvis.desktop_app --dev
```

## Build EXE Prototype

From repository root:

```powershell
pip install -e .[desktop]
pyinstaller scripts/build/JARVIS_DESKTOP_APP.spec --clean --noconfirm
```

Expected output:

```text
dist/JARVIS.exe
```

## Current Scope

This is a wrapper prototype, not the final installer.

It provides:

- backend autostart
- health wait
- desktop window through pywebview when available
- browser fallback
- clean user entrypoint
- PyInstaller build template

It does not yet provide:

- signed installer
- tray icon menu
- auto update UI
- Windows service registration
- full packaged frontend build
- code signing

## Safety Notes

The wrapper does not change JARVIS security behavior.

All B7 safety boundaries still apply:

- mic default off
- Approval Center for medium-risk actions
- direct insert disabled
- clipboard executor requires approval
- memory visible and controllable
- diagnostics visible

## Next Hardening Steps

Recommended next steps:

1. Add tray icon menu.
2. Add app health indicator.
3. Add open logs action.
4. Add repair action.
5. Include frontend build assets in the packaged executable.
6. Create signed installer candidate.
7. Add GitHub Actions release artifact build.
