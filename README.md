<p align="center">
  <img src="docs/assets/jarvis-hero.svg" alt="JARVIS Windows Standalone — Local-First Operator Console" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/xpozer/jarvis-windows-standalone/actions/workflows/ci.yml"><img src="https://github.com/xpozer/jarvis-windows-standalone/actions/workflows/ci.yml/badge.svg" alt="Build"></a>
  <img src="https://img.shields.io/badge/roadmap-B7%20Foundation%20Complete-00ff88.svg" alt="B7 Foundation Complete">
  <img src="https://img.shields.io/badge/desktop-wrapper-prototype-00d4ff.svg" alt="Desktop Wrapper Prototype">
  <img src="https://img.shields.io/badge/installer-candidate-ffcc66.svg" alt="Installer Candidate">
  <img src="https://img.shields.io/badge/python-3.11%20%7C%203.12-00ff88.svg" alt="Python">
  <img src="https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-e6f1ff.svg" alt="Platform">
  <img src="https://img.shields.io/badge/license-MIT-8aa1bd.svg" alt="License">
</p>

<p align="center">
  <b>Local-first Windows AI operator for everyday PC work.</b><br/>
  Dictate, search your own documents, research with sources, and approve safe actions - with industrial-grade safety built in.
</p>

<p align="center">
  <a href="https://xpozer.github.io/jarvis-windows-standalone/"><b>Live Dashboard</b></a> |
  <a href="#quick-install"><b>Quick Install</b></a> |
  <a href="#what-jarvis-can-already-do"><b>What It Does</b></a> |
  <a href="#desktop-app-wrapper"><b>Desktop App</b></a> |
  <a href="#windows-installer-candidate"><b>Installer</b></a> |
  <a href="#roadmap-priority"><b>Roadmap</b></a> |
  <a href="CHANGELOG.md"><b>Changelog</b></a>
</p>

---

<p align="center">
  <a href="https://github.com/xpozer/jarvis-windows-standalone/releases/latest">
    <img src="https://img.shields.io/badge/Download_JARVIS-Windows_Installer-00ff88?style=for-the-badge&logo=windows" alt="Download JARVIS" height="40">
  </a>
</p>

## Why JARVIS

Most AI assistants optimize for convenience first. JARVIS is built for convenience **and** control.

- **Local-first** - your data stays on your machine
- **Mic off by default** - voice starts only when you choose it
- **Risk-aware tools** - actions are classified before they run
- **Approval before side effects** - sensitive actions stay reviewable
- **Visible memory controls** - inspect, edit, export, or delete stored facts
- **Auditability** - understand what happened, when, and why

## What JARVIS can already do

- Turn speech into editable drafts
- Answer questions over local documents with source-linked responses
- Run browser research with captured sources
- Prepare actions and send them through an approval flow
- Expose diagnostics in plain language instead of hiding system state

## See it in action

[![JARVIS live dashboard preview](docs/assets/jarvis-hero.svg)](https://xpozer.github.io/jarvis-windows-standalone/)

Open the [live dashboard](https://xpozer.github.io/jarvis-windows-standalone/) to inspect the product surface before installing it. The repository also includes dedicated product views for dictation, local documents, research, approvals, memory, and diagnostics under `frontend/public/`.

## Try JARVIS in 3 steps

1. Download the latest Windows installer from [Releases](https://github.com/xpozer/jarvis-windows-standalone/releases/latest).
2. Install and launch JARVIS on Windows 10 or Windows 11.
3. Start with dictation, local document Q&A, or source-backed research.

> JARVIS is still in active product hardening. The current build is useful today, while packaging and release polish continue.

## Product direction

JARVIS started with strong industrial workflow capabilities. The current direction is broader: build a private Windows operator that normal people can use every day, then extend it through specialist skills and plugins.

The bet is simple: everyday AI becomes far more useful when it is also inspectable, bounded, and safe by design.

## Desktop App Wrapper

JARVIS now has a desktop wrapper prototype. The HTML, TypeScript and FastAPI stack stays in place, but users can start JARVIS through a Windows app style entrypoint.

```bat
START_JARVIS_APP.bat
```

Or after installing the package:

```powershell
jarvis-app
```

Optional desktop dependencies:

```powershell
pip install -e .[desktop]
```

With `pywebview` installed, JARVIS opens in its own desktop window. Without it, the wrapper falls back to the default browser. The backend is started automatically if it is not already running.

Build prototype EXE:

```powershell
pyinstaller scripts/build/JARVIS_DESKTOP_APP.spec --clean --noconfirm
```

Wrapper documentation: [`docs/desktop-app-wrapper.md`](docs/desktop-app-wrapper.md)

## Windows Installer Candidate

JARVIS now has an Inno Setup based installer candidate.

Build EXE and installer:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build/BUILD_JARVIS_INSTALLER.ps1
```

Expected output:

```text
dist/JARVIS.exe
release/JARVIS-Setup-0.7.0-b7.exe
```

Build and sign with a real certificate:

```powershell
$env:JARVIS_SIGN_CERT_THUMBPRINT = "YOUR_CERT_THUMBPRINT"
powershell -ExecutionPolicy Bypass -File scripts/build/BUILD_JARVIS_INSTALLER.ps1 -Sign
```

Installer documentation: [`docs/windows-installer-candidate.md`](docs/windows-installer-candidate.md)

## B7 Everyday Operator Foundation

**Status: foundation complete.**

B7 does not mean JARVIS is a finished consumer product. It means the mass-user foundation exists and the remaining work is product hardening, packaging and B8/B9/B10 roadmap execution.

Completion document: [`docs/b7-completion.md`](docs/b7-completion.md)

A normal user can now follow this foundation flow:

```text
1. Open first-run setup.
2. Check provider, microphone and workspace readiness.
3. Record or upload audio.
4. Transcribe through Whisper when installed.
5. Create a dictation draft.
6. Create an insert plan.
7. Send the insert plan to Approval Center.
8. Approve the plan.
9. Use the approved clipboard executor.
10. Upload local documents.
11. Ask local document questions with source-linked answers.
12. Run browser research with captured sources.
13. Review pending actions in Approval Center.
14. View, create, delete and export memory.
15. Read diagnostics in plain language.
```

## Everyday Entrypoints

When the backend is running, these are the user-facing pages for B7:

| Page | Purpose |
|---|---|
| `/first-run.html` | first-run setup foundation |
| `/dictate.html` | browser recording, Whisper upload, drafts, insert plans, approval request, approved clipboard executor |
| `/documents.html` | local document upload and source-linked Q&A |
| `/research.html` | browser research with captured sources and local history |
| `/approvals.html` | pending action review with RiskLevel and approve/deny flow |
| `/memory.html` | visible memory, manual facts, deletion and export |
| `/diagnostics.html` | friendly diagnostics with next steps and repair hints |
| `/diagnose.html` | technical diagnostics |

## Roadmap Priority

| Priority | Block | Status | Purpose |
|---:|---|---:|---|
| 1 | B7 Everyday Operator Foundation | Complete | mass-user foundation for normal Windows users |
| 2 | B7 Product Hardening | Active | desktop wrapper, installer, release polish |
| 3 | B8 SkillCompat | Planned | agentskills.io-compatible skill ecosystem bridge |
| 4 | B9 IndustrialPlugin | Planned | specialist industrial skill pack and domain credibility |
| 5 | B10 Platform Expansion | Documented | multi-provider, MCP, Computer Use, mobile, marketplace and launch layer |

Full roadmap: [`ROADMAP.md`](ROADMAP.md)

## Quick Install

```bat
INSTALL_JARVIS.bat
```

Desktop app wrapper:

```bat
START_JARVIS_APP.bat
```

Installer candidate build:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/build/BUILD_JARVIS_INSTALLER.ps1
```

Visible end-user entrypoints stay limited to:

```text
INSTALL_JARVIS.bat
START_JARVIS_APP.bat
START_JARVIS.bat
UPDATE_JARVIS.bat
UNINSTALL_JARVIS.bat
DIAGNOSE.bat
REPAIR.bat
```

## Development Quickstart

```powershell
git clone https://github.com/xpozer/jarvis-windows-standalone.git
cd jarvis-windows-standalone
py -3.11 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -e .[dev]
```

Backend:

```powershell
jarvis version
jarvis status
jarvis-api
Invoke-RestMethod http://127.0.0.1:8000/health
```

Desktop app:

```powershell
pip install -e .[desktop]
jarvis-app
```

Frontend:

```powershell
cd frontend
npm install
npm run dev
npm run typecheck
npm run build
```

## Security Model

| Principle | Meaning |
|---|---|
| Local first | no external telemetry by default |
| Mic default off | voice is never silently always-on |
| Push to talk | speech is intentionally triggered |
| Read / Draft / Execute | normal-user language for RiskLevels |
| Approval Gates | JARVIS asks before side effects |
| AuditLog | important actions are locally traceable |
| WindowsAllowlist | local file access stays scoped |
| Memory control | memory can be viewed, deleted and exported |

Report security issues privately. See [`SECURITY.md`](SECURITY.md).

## Architecture

| Document | Purpose |
|---|---|
| [`docs/desktop-app-wrapper.md`](docs/desktop-app-wrapper.md) | desktop wrapper prototype |
| [`docs/windows-installer-candidate.md`](docs/windows-installer-candidate.md) | installer candidate and signing preparation |
| [`docs/architecture/B7_EVERYDAY_OPERATOR.md`](docs/architecture/B7_EVERYDAY_OPERATOR.md) | mass adoption architecture |
| [`docs/b7-completion.md`](docs/b7-completion.md) | B7 foundation completion summary |
| [`COMPARISON.md`](COMPARISON.md) | project comparison |

## Tests

Backend:

```powershell
ruff check .
black --check .
pytest
```

Frontend:

```powershell
cd frontend
npm install
npm run typecheck
npm run build
```

## Roadmap and Status

| File | Purpose |
|---|---|
| [`ROADMAP.md`](ROADMAP.md) | B1 to B10 roadmap |
| [`PROJECT_STATUS.md`](PROJECT_STATUS.md) | current status, risks and next steps |
| [`CHANGELOG.md`](CHANGELOG.md) | versioned changes |
| [`docs/b7-smoke-test.md`](docs/b7-smoke-test.md) | B7 foundation smoke test |
| [`docs/b7-release-checklist.md`](docs/b7-release-checklist.md) | B7 release hardening checklist |
| [`docs/desktop-app-wrapper.md`](docs/desktop-app-wrapper.md) | desktop wrapper prototype |
| [`docs/windows-installer-candidate.md`](docs/windows-installer-candidate.md) | installer candidate and signing preparation |
| [`LAUNCH.md`](LAUNCH.md) | 90-day launch plan |
| [`COMPARISON.md`](COMPARISON.md) | comparison against alternatives |
| [`docs/ECOSYSTEM_REFERENCES.md`](docs/ECOSYSTEM_REFERENCES.md) | inspiration sources and clean-room adoption rules |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | contribution guide |
| [`NOTICE.md`](NOTICE.md) | acknowledgments and compatibility notes |

## License

This project is licensed under the MIT License. See [`LICENSE`](LICENSE).

Copyright Julien Negro.
