# Windows Installer Candidate

This document describes the B7 one-click Windows installer candidate.

## Goal

JARVIS should be installable like a normal Windows application.

The installer candidate keeps the current architecture:

```text
JARVIS.exe desktop wrapper
FastAPI backend inside the local app process
HTML / TypeScript UI served locally
B7 safety model unchanged
```

## Added Files

| File | Purpose |
|---|---|
| `installer/inno/JARVIS.iss` | Inno Setup installer definition |
| `scripts/build/BUILD_JARVIS_INSTALLER.ps1` | build script for EXE and installer |
| `scripts/build/SIGN_JARVIS_ARTIFACT.ps1` | code signing helper |
| `installer/assets/README.md` | installer asset notes |

## Requirements

### Required

- Windows 10 or Windows 11
- Python 3.11 or 3.12
- project virtual environment
- Inno Setup 6 for installer creation

### Optional for signing

- Windows SDK with `signtool.exe`
- valid code signing certificate
- certificate thumbprint in `JARVIS_SIGN_CERT_THUMBPRINT`

## Build Desktop EXE and Installer

From repository root:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build/BUILD_JARVIS_INSTALLER.ps1
```

Expected outputs:

```text
dist/JARVIS.exe
release/JARVIS-Setup-0.7.0-b7.exe
```

## Build Without Rebuilding EXE

Use this when `dist/JARVIS.exe` already exists:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build/BUILD_JARVIS_INSTALLER.ps1 -SkipExeBuild
```

## Build and Sign

Signing requires a real certificate. This project does not include one.

```powershell
$env:JARVIS_SIGN_CERT_THUMBPRINT = "YOUR_CERT_THUMBPRINT"
powershell -ExecutionPolicy Bypass -File scripts/build/BUILD_JARVIS_INSTALLER.ps1 -Sign
```

## Sign Existing Artifact

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build/SIGN_JARVIS_ARTIFACT.ps1 -Path release/JARVIS-Setup-0.7.0-b7.exe -CertificateThumbprint YOUR_CERT_THUMBPRINT
```

## Local Test Install

1. Build installer.
2. Run `release/JARVIS-Setup-0.7.0-b7.exe`.
3. Install without admin rights where possible.
4. Launch JARVIS from the Start Menu.
5. Confirm first-run page opens.
6. Confirm uninstall removes installed app files.

## Installer Icon

The Inno Setup script references:

```text
installer/assets/jarvis.ico
```

A real icon file should be added before public release. Local and CI builds can still run without it; the installer script only sets `SetupIconFile` when `installer/assets/jarvis.ico` exists.

## Security and Trust

Code signing is prepared but not automatic.

A public release should not be described as signed unless:

1. `signtool verify /pa /v` passes for `JARVIS.exe`.
2. `signtool verify /pa /v` passes for the installer.
3. The release notes mention the signing certificate owner.

## B7 Safety Model Remains

The installer does not change runtime behavior:

- microphone remains default off
- direct app insertion remains disabled
- Approval Center remains the gate for medium-risk actions
- clipboard executor still requires approved status
- memory remains visible, deletable and exportable

## Public Release Gate

Before publishing the installer:

- run `docs/b7-smoke-test.md`
- run `docs/b7-release-checklist.md`
- test install on a clean Windows machine
- test uninstall
- confirm no runtime data, secrets or `.venv` folders are packaged
- confirm installer is signed if advertised as signed
