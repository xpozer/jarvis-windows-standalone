<p align="center">
  <img src="docs/assets/orb-hero.svg" alt="JARVIS orb — local-first Windows AI operator" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/xpozer/jarvis-windows-standalone/actions/workflows/ci.yml"><img src="https://github.com/xpozer/jarvis-windows-standalone/actions/workflows/ci.yml/badge.svg" alt="Build"></a>
  <img src="https://img.shields.io/badge/roadmap-B12%20Hardening-00ff88.svg" alt="B12 Hardening">
  <img src="https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-e6f1ff.svg" alt="Platform">
  <img src="https://img.shields.io/badge/local--first-yes-00d4ff.svg" alt="Local first">
  <img src="https://img.shields.io/badge/license-MIT-8aa1bd.svg" alt="License">
</p>

<p align="center">
  <b>Local-first Windows AI operator for all-day PC work.</b><br/>
  Dictate, search your documents, manage open loops, draft communications, and approve safe actions — with privacy and control kept visible.
</p>

<p align="center">
  <a href="https://xpozer.github.io/jarvis-windows-standalone/"><b>Live Dashboard</b></a> |
  <a href="#the-orb-is-the-interface"><b>The Orb</b></a> |
  <a href="#what-jarvis-can-already-do"><b>What It Does</b></a> |
  <a href="#product-surfaces"><b>Product Surfaces</b></a> |
  <a href="#try-jarvis-in-3-steps"><b>Try It</b></a> |
  <a href="PROJECT_STATUS.md"><b>Status</b></a> |
  <a href="ROADMAP.md"><b>Roadmap</b></a>
</p>

---

<p align="center">
  <a href="https://github.com/xpozer/jarvis-windows-standalone/releases/latest">
    <img src="https://img.shields.io/badge/Download_latest_release-00ff88?style=for-the-badge&logo=windows" alt="Download latest JARVIS release" height="40">
  </a>
</p>

## The orb is the interface

The orb is not decoration. It is JARVIS's visible center of gravity: the part users read first, remember first, and use to understand what the system is doing.

Its states make the assistant legible at a glance:

| Orb state | Meaning |
|---|---|
| **Idle** | ready, local, waiting |
| **Listening** | microphone intentionally active |
| **Thinking** | reasoning or tool work in progress |
| **Speaking** | response or output flowing |

That is why the visual identity of JARVIS leads with the orb rather than a generic dashboard screenshot.

## Why JARVIS

Most assistants optimize for isolated tasks. JARVIS is being built as an **all-day local operator**: useful from first setup through daily briefing, document work, memory, drafts, approvals, and safe automation.

- **Local-first** - your data stays on your machine
- **Mic off by default** - voice starts only when you choose it
- **Approval before side effects** - sensitive actions stay reviewable
- **Visible memory controls** - inspect, explain, export, or forget what is stored
- **Workspace-aware** - keep work, life areas, and context separated
- **Auditability** - understand what happened, when, and why

## What JARVIS can already do

- Turn speech into editable drafts
- Answer questions over local documents with source-linked responses
- Run browser research with captured sources
- Track open loops, tasks, reminders, and daily context
- Support email, focus, contact memory, and mobile companion foundations
- Prepare actions and route them through approval flows
- Expose diagnostics and memory behavior in plain language

## Product surfaces

The repository already includes dedicated UI surfaces for the product's main flows:

| Surface | Purpose |
|---|---|
| `jarvis-first-run.html` | onboarding and readiness |
| `jarvis-dictate.html` | dictation and draft flow |
| `jarvis-documents.html` | local document work |
| `jarvis-research.html` | source-backed research |
| `jarvis-approvals.html` | reviewable actions |
| `jarvis-memory.html` | memory controls |
| `jarvis-diagnostics.html` | plain-language diagnostics |
| `jarvis-lifeos-command-center.html` | broader daily-life layer |

## See it in action

Open the [live dashboard](https://xpozer.github.io/jarvis-windows-standalone/) to inspect the current product surface before installing it.

## Try JARVIS in 3 steps

1. Download the latest release from [Releases](https://github.com/xpozer/jarvis-windows-standalone/releases/latest).
2. Install and launch JARVIS on Windows 10 or Windows 11.
3. Start with dictation, local documents, a briefing flow, or source-backed research.

> Current phase: **B12 All-Day Assistant Hardening and Polish**. The platform and daily-life foundations exist; the active work is turning them into a product a normal user can rely on every day.

## Product direction

JARVIS started with strong specialist workflows, then expanded through B7 Everyday Operator, B8 SkillCompat, B10 platform breadth, and B11 daily-life foundations.

The current strategic focus is B12: depth, reliability, and UX polish — the difference between "it exists" and "I use it every day." Specialist industrial capability remains available as an extension path, not the main public story.

## Security model

| Principle | Meaning |
|---|---|
| Local first | no external telemetry by default |
| Mic default off | voice is never silently always-on |
| Approval gates | JARVIS asks before side effects |
| Risk levels | read, draft, and execute stay distinct |
| Audit trail | important behavior is traceable |
| Memory control | stored facts stay visible and manageable |
| Workspace scope | context can stay separated by life area or workspace |

Report security issues privately. See [`SECURITY.md`](SECURITY.md).

## Development quickstart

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

Frontend:

```powershell
cd frontend
npm install
npm run dev
npm run typecheck
npm run build
```

## Key documents

| File | Purpose |
|---|---|
| [`PROJECT_STATUS.md`](PROJECT_STATUS.md) | public status snapshot |
| [`ROADMAP.md`](ROADMAP.md) | strategic sequencing and milestones |
| [`CHANGELOG.md`](CHANGELOG.md) | versioned changes |
| [`COMPARISON.md`](COMPARISON.md) | positioning and trade-offs |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | contribution guide |
| [`SECURITY.md`](SECURITY.md) | security policy |

## License

This project is licensed under the MIT License. See [`LICENSE`](LICENSE).

Copyright Julien Negro.
