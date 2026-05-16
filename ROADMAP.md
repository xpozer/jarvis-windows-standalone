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

B7 turned JARVIS into a local-first everyday Windows operator for non-developers.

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

[rest of roadmap unchanged]
