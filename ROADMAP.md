# JARVIS Roadmap

JARVIS is a local-first Windows AI operator for all-day PC work. The roadmap is organized into production blocks, and every block must preserve the core identity: AgentRegistry, ToolRegistry with RiskLevels, ConfirmationFlow, AuditLog, DiagCenter 2.0, and WindowsAllowlist.

## Current Strategic State

JARVIS has already moved beyond the original mass-adoption foundation phase.

The maturity arc is now:

1. **B7 Everyday Operator** - established the first broad user-facing foundation
2. **B8 SkillCompat** - opened the extension path
3. **B9 IndustrialPlugin** - preserved specialist depth as an optional layer
4. **B10 Platform Expansion** - added breadth across the wider platform
5. **B11 Daily Life Layer** - added everyday-life foundations
6. **B12 All-Day Assistant** - current phase: hardening, coherence, and polish

The industrial use case stays important, but it remains an extension path behind the broader all-day product layer. The first public value proposition should be understandable without SAP, VDE, DGUV, or industrial planning knowledge.

## Product North Star

JARVIS should become:

> A local-first Windows AI operator that helps you manage all-day PC work: dictation, documents, research, communication drafts, open loops, memory, and safe actions under visible user control.

Industrial-grade safety remains the differentiator:

- AgentRegistry
- ToolRegistry with RiskLevels
- ConfirmationFlow
- AuditLog
- DiagCenter 2.0
- WindowsAllowlist

---

## B1 Foundation

**Status:** Complete

Foundation for local-first state, 14 JSON stores, AuditLog and AgentRegistry.

## B2 Agent System

**Status:** Complete

ToolRegistry, RiskLevels, ConfirmationFlow, schema validation and DiagAgent.

## B3 WorkAgent + Knowledge

**Status:** Complete

SAP, Mail, LNW, FSM, VDE, DGUV, cost logic and source-based knowledge chunks. This remains a strong specialist module but is no longer the primary public positioning.

## B4 DiagCenter 2.0 + Security

**Status:** Complete

Log analysis, error-to-fix mapping and WindowsAllowlist.

## B5 Dashboard + UI

**Status:** Complete

13 UI pages, GitHub Pages boot dashboard and voice with microphone default off.

## B6 Installer + QA

**Status:** Complete

Windows installer, repair flow, QA suite and code-signing-ready release path.

---

# B7 Everyday Operator: Mass Adoption Layer

**Status:** Foundation complete

> Historical milestone: B7 established the first broad user-facing layer. The current roadmap phase is B12 All-Day Assistant hardening and polish.

Full completion summary:

```text
docs/b7-completion.md
```

## Goal and Strategic Lever

B7 turns JARVIS into a local-first everyday Windows operator for non-developers.

Strategic lever: broad user value before ecosystem expansion. A normal Windows user should install JARVIS, speak to it, dictate into any app, drag in a document, ask questions, research with sources and approve safe actions without understanding Python, Node, Ollama, ports or developer tooling.

B7 is the mass-user foundation because most users do not need an industrial plugin first. They need a private assistant that helps with daily PC work.

## Completed B7 Capabilities

| Capability | Status |
|---|---:|
| First-run setup foundation | complete |
| First-run wizard shell | complete |
| Provider readiness foundation | complete |
| Microphone safety readiness | complete |
| Workspace readiness | complete |
| Dictation state | complete |
| Whisper capture | complete |
| Browser recording | complete |
| Hotkey plan | complete |
| Hotkey runner prototype | complete |
| Windows hotkey runner skeleton | complete |
| Dictation drafts | complete |
| Insert plans | complete |
| Insert plan approvals | complete |
| Approved clipboard executor | complete |
| Local document ingestion | complete |
| Source-linked document chat | complete |
| Browser research source capture | complete |
| Approval Center | complete |
| Memory Control Center | complete |
| Friendly DiagCenter messages | complete |

## Target Users

Primary users:

- normal Windows users who want a private local AI assistant
- students and learners who work with PDFs and notes
- office workers who write emails, reports and summaries
- power users who want safe automation without giving an agent uncontrolled access
- self-hosted and local AI users who want a polished Windows experience

Secondary users:

- developers who want a local operator shell
- industrial users who later benefit from B9 skills
- OpenJarvis and AI-agent users who want a Windows-first alternative

## Core User Jobs

B7 now provides foundation support for these jobs:

1. Dictate anywhere: hotkey signal bridge, browser recording, Whisper draft flow and approved clipboard executor.
2. Understand documents locally: upload local documents and ask source-linked questions.
3. Research with sources: run browser research, capture sources and keep local history.
4. Draft everyday text: dictation drafts and safe insert plans.
5. Execute safe actions: approval before side effects, clipboard executor only after approval.
6. Remember with control: visible memory with add, delete and export controls.
7. Understand issues: friendly diagnostics with next steps and repair hints.

## Scope Delivered

Delivered in B7 foundation:

- first-run setup wizard shell
- provider readiness state
- microphone safety state
- workspace readiness state
- push-to-talk dictation state
- browser recording path
- Whisper transcription path when dependency is installed
- hotkey configuration and safe signal bridge
- Windows hotkey runner skeleton script
- dictation drafts
- insert plan creation
- Approval Center link for insert plans
- approved clipboard executor
- local document ingestion foundation
- source-linked document chat foundation
- browser research source capture
- local research history
- Approval Center foundation
- Memory Control Center foundation
- Friendly DiagCenter foundation
- B7 completion smoke test

Out of B7 foundation scope and moved to hardening:

- signed one-click installer
- real OS-level keyboard hook implementation
- tray icon UX
- persistent system notification
- stronger retrieval and vector search
- full webpage extraction for research
- release build QA on a clean Windows machine

## Dependencies to B1 to B6

| Existing block | Dependency usage in B7 |
|---|---|
| B1 AgentRegistry | Everyday roles: DictationAgent, DocumentAgent, ResearchAgent, TaskAgent |
| B1 AuditLog | Records dictation insertion, document indexing, research and approvals |
| B2 ToolRegistry | Everyday actions are still governed tools |
| B2 RiskLevels | read/draft/execute model for normal users |
| B2 ConfirmationFlow | Any write, send, click or file change requires approval |
| B3 Knowledge | Reframed as Local Documents and Personal Library |
| B4 DiagCenter 2.0 | Friendly diagnostics and one-click repair hints |
| B4 WindowsAllowlist | Document folders and output folders stay scoped |
| B5 UI | Everyday dashboard replaces industrial-first positioning |
| B6 Installer + QA | One-click onboarding and smoke-tested release packaging |

## Remaining Risks with Mitigation

| Risk | Impact | Mitigation |
|---|---:|---|
| Setup remains too technical | high | Product hardening should prioritize signed installer and release ZIP validation |
| Real hotkey still skeleton-only | medium | Implement native tray runner after foundation if B7 hardening is prioritized |
| Users fear automation | medium | Direct insert remains disabled; approved clipboard executor is review-first |
| Local document retrieval is basic | medium | Add vector search and richer citations in product hardening |
| Browser research gives weak sources | medium | Add full-page extraction and source scoring later |
| Memory feels creepy | low | Memory Control Center exposes overview, add, delete and export |
| UI still feels like a developer tool | medium | B10 installer and onboarding track should polish consumer UX |

## Acceptance Criteria Status

B7 foundation acceptance status:

- complete first-run setup without opening a terminal, foundation shell available
- test microphone and push-to-talk state, foundation available
- create dictation drafts from browser recording or upload
- create insert plan from dictated text
- link insert plan to Approval Center
- execute approved clipboard path without direct app typing
- add local document collection through upload foundation
- ask questions about documents and see source references
- run browser research task and receive captured sources
- see pending approvals in one place
- approve or reject a medium-risk action
- view, add, delete and export memory items
- run diagnostics and understand next steps in plain language

Remaining product hardening:

- signed one-click installer
- real OS-level global hotkey
- full clean-machine release QA

## KPIs after Release

Measured 90 days after public B7 release:

| KPI | Target |
|---|---:|
| GitHub stars | +500 |
| Forks | +75 |
| External contributors | 10 |
| Release downloads | 2,500 |
| First-run completion rate | >70% |
| Dictation success rate | >90% |
| Document chat success rate | >85% |
| Approval rejection visibility | 100% of medium/high-risk actions |
| Discord/GitHub Discussion posts | 200 |
| Critical privacy/security incidents | 0 |

---

# B8 SkillCompat: agentskills.io Compatibility Layer

[remaining roadmap content preserved in source repository]
