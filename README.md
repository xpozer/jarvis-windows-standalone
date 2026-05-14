<p align="center">
  <img src="docs/assets/jarvis-hero.svg" alt="JARVIS Windows Standalone — Local-First Operator Console" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/xpozer/jarvis-windows-standalone/actions/workflows/ci.yml"><img src="https://github.com/xpozer/jarvis-windows-standalone/actions/workflows/ci.yml/badge.svg" alt="Build"></a>
  <img src="https://img.shields.io/badge/roadmap-B7%20Foundation%20Complete-00ff88.svg" alt="B7 Foundation Complete">
  <img src="https://img.shields.io/badge/desktop-wrapper-prototype-00d4ff.svg" alt="Desktop Wrapper Prototype">
  <img src="https://img.shields.io/badge/python-3.11%20%7C%203.12-00ff88.svg" alt="Python">
  <img src="https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-e6f1ff.svg" alt="Platform">
  <img src="https://img.shields.io/badge/license-MIT-8aa1bd.svg" alt="License">
</p>

<p align="center">
  <b>Local-first Windows AI operator for everyday PC work.</b><br/>
  Dictation · Local Documents · Research · Safe Actions · Memory Control · Friendly Diagnostics
</p>

<p align="center">
  <a href="https://xpozer.github.io/jarvis-windows-standalone/"><b>Live Dashboard</b></a> ·
  <a href="#quick-install"><b>Quick Install</b></a> ·
  <a href="#desktop-app-wrapper"><b>Desktop App</b></a> ·
  <a href="#b7-everyday-operator-foundation"><b>B7 Complete</b></a> ·
  <a href="#everyday-entrypoints"><b>Everyday Entrypoints</b></a> ·
  <a href="#roadmap-priority"><b>Roadmap</b></a> ·
  <a href="ROADMAP.md"><b>Full Roadmap</b></a>
</p>

---

## What is JARVIS?

JARVIS is a local-first Windows AI operator that helps you talk to your PC, dictate, understand your documents, research with sources, draft everyday text, approve safe actions and keep your data private.

JARVIS started with strong industrial workflow capabilities. The current product direction is broader: make the local Windows assistant useful for normal people first, then expand it through skills and specialist plugins.

The differentiator is industrial-grade safety for everyday use:

- RiskLevels for tools and actions
- ConfirmationFlow before side effects
- Approval Center for reviewable actions
- AuditLog for traceability
- DiagCenter 2.0 for self-healing diagnostics
- WindowsAllowlist for local filesystem boundaries
- microphone default off
- visible memory controls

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

## What JARVIS should become

| User job | Everyday value | Safety model |
|---|---|---|
| Dictate anywhere | Speak, review text and move it safely into another app | mic default off, draft first, approval where needed |
| Understand documents | Upload PDFs, Word, Excel, text files and ask questions | local-first processing, source references |
| Research with sources | Research a topic and get cited summaries | source-first output, local history |
| Draft text | Emails, messages, notes, summaries and checklists | drafts before write or send |
| Safe actions | Let JARVIS prepare changes, then approve or deny | Approval Center and RiskLevels |
| Memory control | Save only useful context and delete it anytime | memory viewer, delete and export controls |
| Troubleshooting | Understand what is wrong and what to do next | Friendly DiagCenter, technical view still available |

## Demo Flow

```text
1. Start JARVIS.
2. Open /first-run.html.
3. Open /dictate.html and create a transcript draft.
4. Create an insert plan and request approval.
5. Open /approvals.html and approve the pending dictation request.
6. Return to /dictate.html and run the approved clipboard executor.
7. Open /documents.html and upload a test file.
8. Ask a document question and check the source references.
9. Open /research.html and run a source capture query.
10. Open /memory.html and export memory.
11. Open /diagnostics.html and check the friendly status output.
```

## Ecosystem inspired, not code copied

JARVIS intentionally learns from strong local AI and agent projects. The default strategy is clean-room implementation: study the public product pattern, rebuild it inside the JARVIS architecture and preserve license boundaries.

| Project | Link | What JARVIS should learn |
|---|---|---|
| OpenJarvis | https://github.com/open-jarvis/OpenJarvis | local-first personal AI framing, ecosystem thinking, simple onboarding, evaluation mindset |
| isair/jarvis | https://github.com/isair/jarvis | private voice assistant positioning, offline dictation, memory privacy, MCP/tool thinking |
| Open Interpreter | https://github.com/openinterpreter/open-interpreter | natural-language computer control, explicit approval before execution, local model flexibility |
| AnythingLLM | https://github.com/Mintplex-Labs/anything-llm | document chat, workspaces, desktop UX, local-by-default value proposition |

Code reuse is allowed only after license review, attribution and NOTICE updates. Apache 2.0 code can be reused only with proper license compliance. Projects with unclear, personal or commercial restrictions must be treated as inspiration only.

Reference document: [`docs/ECOSYSTEM_REFERENCES.md`](docs/ECOSYSTEM_REFERENCES.md)

## Roadmap Priority

| Priority | Block | Status | Purpose |
|---:|---|---:|---|
| 1 | B7 Everyday Operator Foundation | Complete | mass-user foundation for normal Windows users |
| 2 | B7 Product Hardening | Active | desktop wrapper, installer, release polish |
| 3 | B8 SkillCompat | Planned | agentskills.io-compatible skill ecosystem bridge |
| 4 | B9 IndustrialPlugin | Planned | specialist industrial skill pack and domain credibility |
| 5 | B10 Platform Expansion | Documented | multi-provider, MCP, Computer Use, mobile, marketplace and launch layer |

Existing foundation:

| Block | Status | Capability |
|---|---:|---|
| B1 Foundation | Complete | Data model, JSON stores, AuditLog, AgentRegistry |
| B2 Agent System | Complete | ToolRegistry, RiskLevels, ConfirmationFlow, schema validation, DiagAgent |
| B3 WorkAgent + Knowledge | Complete | SAP, Mail, LNW, FSM, VDE, DGUV, cost logic, source-based knowledge chunks |
| B4 DiagCenter 2.0 + Security | Complete | Log analysis, error-to-fix mapping, WindowsAllowlist |
| B5 Dashboard + UI | Complete | UI pages, GitHub Pages dashboard, voice with mic default off |
| B6 Installer + QA | Complete | Windows installer, repair flow, QA suite, code-signing-ready release path |

Full roadmap: [`ROADMAP.md`](ROADMAP.md)

## Why JARVIS over alternatives

| Capability | JARVIS | OpenJarvis | isair/jarvis | Microsoft JARVIS |
|---|---|---|---|---|
| Primary focus | local-first Windows everyday operator | local-first personal AI framework | private local voice assistant | research system connecting LLMs with ML models |
| Windows mass-user target | first-class roadmap priority | developer/research leaning | macOS-first emphasis in many flows | not a Windows product |
| Dictation anywhere | B7 foundation complete | not primary differentiator | strong feature direction | no |
| Local document chat | B7 foundation complete | possible through ecosystem | possible through tools | research-oriented |
| Safe action model | RiskLevels + ConfirmationFlow + Approval Center + AuditLog | varies by agent | different control model | research orchestration |
| Self-healing diagnostics | DiagCenter 2.0 + friendly layer | doctor-style checks | local diagnostics vary | no productized Windows layer |
| WindowsAllowlist boundary | yes | no dedicated equivalent | no dedicated equivalent | no |
| Industrial plugin depth | B9 planned | compatible target | no | no |
| License | MIT | Apache 2.0 | project license applies | MIT |

See [`COMPARISON.md`](COMPARISON.md) for the full comparison.

## Quick Install

```bat
INSTALL_JARVIS.bat
```

Desktop app wrapper:

```bat
START_JARVIS_APP.bat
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

## Dashboard

The HUD dashboard lives in [`docs/index.html`](docs/index.html) and is published through GitHub Pages:

```text
https://xpozer.github.io/jarvis-windows-standalone/
```

![JARVIS Dashboard](docs/assets/jarvis-hero.svg)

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
| [`docs/architecture/B7_EVERYDAY_OPERATOR.md`](docs/architecture/B7_EVERYDAY_OPERATOR.md) | mass adoption architecture |
| [`docs/b7-completion.md`](docs/b7-completion.md) | B7 foundation completion summary |
| [`docs/architecture/B7_SKILLCOMPAT.md`](docs/architecture/B7_SKILLCOMPAT.md) | legacy B7 name, now B8 SkillCompat details |
| [`docs/architecture/B8_INDUSTRIAL_PLUGIN.md`](docs/architecture/B8_INDUSTRIAL_PLUGIN.md) | legacy B8 name, now B9 IndustrialPlugin details |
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
| [`LAUNCH.md`](LAUNCH.md) | 90-day launch plan |
| [`COMPARISON.md`](COMPARISON.md) | comparison against alternatives |
| [`docs/ECOSYSTEM_REFERENCES.md`](docs/ECOSYSTEM_REFERENCES.md) | inspiration sources and clean-room adoption rules |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | contribution guide |
| [`NOTICE.md`](NOTICE.md) | acknowledgments and compatibility notes |

## License

This project is licensed under the MIT License. See [`LICENSE`](LICENSE).

Copyright Julien Negro.
