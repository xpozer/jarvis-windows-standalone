# Windows Installer Candidate

This document describes the one-click Windows installer path for the current JARVIS product line.

## Goal

JARVIS should be installable like a normal Windows application.

The installer path keeps the current architecture:

```text
JARVIS.exe desktop wrapper
FastAPI backend inside the local app process
HTML / TypeScript UI served locally
local-first safety model unchanged
```

## Added files

| File | Purpose |
|---|---|
| `installer/inno/JARVIS.iss` | Inno Setup installer definition |
| `scripts/build/BUILD_JARVIS_INSTALLER.ps1` | build script for EXE and installer |
| `scripts/build/SIGN_JARVIS_ARTIFACT.ps1` | code-signing helper |
| `installer/assets/README.md` | installer asset notes |

## Requirements

### Required

- Windows 10 or Windows 11
- Python 3.11 or 3.12
- project virtual environment
- Inno Setup 6 for installer creation

### Optional for signing

- Windows SDK with `signtool.exe`
- valid code-signing certificate
- certificate thumbprint in `JARVIS_SIGN_CERT_THUMBPRINT`

## Build desktop EXE and installer

From repository root:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build/BUILD_JARVIS_INSTALLER.ps1
```

Expected outputs currently follow the configured build script naming.

## Build and sign

Signing requires a real certificate. This project does not include one.

```powershell
$env:JARVIS_SIGN_CERT_THUMBPRINT = "YOUR_CERT_THUMBPRINT"
powershell -ExecutionPolicy Bypass -File scripts/build/BUILD_JARVIS_INSTALLER.ps1 -Sign
```

## Security and trust

A public release should not be described as signed unless:

1. `signtool verify /pa /v` passes for `JARVIS.exe`.
2. `signtool verify /pa /v` passes for the installer.
3. The release notes mention the signing certificate owner.

The installer does not change the product safety model:

- microphone remains default off
- sensitive actions remain approval-gated
- auditability remains visible
- local memory remains inspectable and controllable

## Public release gate

Before publishing the installer:

- run the current smoke tests for the release scope
- test install on a clean Windows machine
- test uninstall
- confirm no runtime data, secrets, or `.venv` folders are packaged
- confirm installer is signed if advertised as signed
- ensure the release notes describe the current roadmap phase, not only a historical milestone
