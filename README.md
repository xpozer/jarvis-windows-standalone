<p align="center">
  <img src="docs/assets/jarvis-hero.svg" alt="JARVIS Windows Standalone — Local-First Operator Console" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/xpozer/jarvis-windows-standalone/actions/workflows/ci.yml"><img src="https://github.com/xpozer/jarvis-windows-standalone/actions/workflows/ci.yml/badge.svg" alt="Build"></a>
  <img src="https://img.shields.io/badge/version-B6.8.5-00d4ff.svg" alt="Version">
  <img src="https://img.shields.io/badge/python-3.11%20%7C%203.12-00ff88.svg" alt="Python">
  <img src="https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-e6f1ff.svg" alt="Platform">
  <img src="https://img.shields.io/badge/license-MIT-8aa1bd.svg" alt="License">
</p>

<p align="center">
  <b>Local-first Windows AI operator for everyday PC work.</b><br/>
  Dictation · Local Documents · Research · Safe Actions · Memory Control · DiagCenter · Voice
</p>

<p align="center">
  <a href="https://xpozer.github.io/jarvis-windows-standalone/"><b>Live Dashboard</b></a> ·
  <a href="#quick-install"><b>Quick Install</b></a> ·
  <a href="#b7-everyday-operator"><b>Everyday Operator</b></a> ·
  <a href="#ecosystem-inspired-not-code-copied"><b>Ecosystem</b></a> ·
  <a href="#roadmap-priority"><b>Roadmap</b></a> ·
  <a href="ROADMAP.md"><b>Full Roadmap</b></a>
</p>

---

## What is JARVIS?

JARVIS is a local-first Windows AI operator that helps you talk to your PC, dictate anywhere, understand your documents, research with sources, draft everyday text, automate safe actions and keep your data private.

JARVIS started with strong industrial workflow capabilities, but the strategic priority is now broader: make the local Windows assistant useful for normal people first, then extend it through skills and specialist plugins.

The differentiator is industrial-grade safety for everyday use:

- RiskLevels for tools and actions
- ConfirmationFlow before side effects
- AuditLog for traceability
- DiagCenter 2.0 for self-healing diagnostics
- WindowsAllowlist for local filesystem boundaries
- microphone default off

## What JARVIS should become

| User job | Everyday value | Safety model |
|---|---|---|
| Dictate anywhere | Press hotkey, speak, insert text into any active app | visible recording state, approval policy where needed |
| Understand documents | Drop PDFs, Word, Excel, text files and ask questions | local-first document processing, source references |
| Research with sources | Research a topic and get cited summaries | source-first output, confidence notes |
| Draft text | Emails, messages, notes, summaries and checklists | drafts before send or write |
| Plan tasks | Daily plans, reminders and open loops | user-visible task state |
| Safe actions | Let JARVIS prepare changes, then approve or deny | read/draft/execute model |
| Memory control | Save only what you choose and delete it anytime | memory viewer, edit, delete and forget controls |

## Demo Flow

The new mass-user demo flow is not industrial first. It is everyday first:

```text
1. Install JARVIS.
2. Complete first-run setup without a terminal.
3. Press a hotkey and dictate into any active app.
4. Drop a PDF or document folder into JARVIS.
5. Ask a question and receive an answer with source references.
6. Run a browser research task with citations.
7. Create a draft email or message.
8. Approve or reject any action before JARVIS changes something.
9. View, edit or delete what JARVIS remembers.
```

## B7 Everyday Operator

B7 is the new top roadmap priority.

Goal:

> Make JARVIS useful for a normal Windows user within the first 10 minutes.

B7 focuses on:

- one-click Windows onboarding
- first-run wizard
- plain language model/provider setup
- microphone test and push-to-talk
- global dictation hotkey
- local document ingestion and chat
- browser research with citations
- draft writer for emails, messages and notes
- Approval Center for safe actions
- personal memory viewer/editor/delete
- friendly diagnostics and repair

Architecture: [`docs/architecture/B7_EVERYDAY_OPERATOR.md`](docs/architecture/B7_EVERYDAY_OPERATOR.md)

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

JARVIS is built on six completed core blocks and now shifts toward a mass-usable product path.

| Priority | Block | Status | Purpose |
|---:|---|---:|---|
| 1 | B7 Everyday Operator | Planned | Mass adoption layer for normal Windows users |
| 2 | B8 SkillCompat | Planned | agentskills.io-compatible skill ecosystem bridge |
| 3 | B9 IndustrialPlugin | Planned | specialist industrial skill pack and domain credibility |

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
| Dictation anywhere | B7 priority | not primary differentiator | strong feature direction | no |
| Local document chat | B7 priority | possible through ecosystem | possible through tools | research-oriented |
| Safe action model | RiskLevels + ConfirmationFlow + AuditLog | varies by agent | different control model | research orchestration |
| Self-healing diagnostics | DiagCenter 2.0 | doctor-style checks | local diagnostics vary | no productized Windows layer |
| WindowsAllowlist boundary | yes | no dedicated equivalent | no dedicated equivalent | no |
| Industrial plugin depth | B9 planned | compatible target | no | no |
| License | MIT | Apache 2.0 | project license applies | MIT |

See [`COMPARISON.md`](COMPARISON.md) for the full comparison.

## Quick Install

```bat
INSTALL_JARVIS.bat
```

Visible end-user entrypoints stay limited to:

```text
INSTALL_JARVIS.bat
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
| Memory control | memory can be viewed, edited and deleted |

Report security issues privately. See [`SECURITY.md`](SECURITY.md).

## Architecture

| Document | Purpose |
|---|---|
| [`docs/architecture/B7_EVERYDAY_OPERATOR.md`](docs/architecture/B7_EVERYDAY_OPERATOR.md) | mass adoption architecture |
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
| [`ROADMAP.md`](ROADMAP.md) | B1 to B9 roadmap with B7 as top priority |
| [`PROJECT_STATUS.md`](PROJECT_STATUS.md) | current status, risks and next steps |
| [`CHANGELOG.md`](CHANGELOG.md) | versioned changes |
| [`LAUNCH.md`](LAUNCH.md) | 90-day launch plan |
| [`COMPARISON.md`](COMPARISON.md) | comparison against alternatives |
| [`docs/ECOSYSTEM_REFERENCES.md`](docs/ECOSYSTEM_REFERENCES.md) | inspiration sources and clean-room adoption rules |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | contribution guide |
| [`NOTICE.md`](NOTICE.md) | acknowledgments and compatibility notes |

## License

This project is licensed under the MIT License. See [`LICENSE`](LICENSE).

Copyright Julien Negro.
