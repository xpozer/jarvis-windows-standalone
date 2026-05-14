# JARVIS Project Status

This file shows the current project status at a glance. It complements `CHANGELOG.md`.

The changelog records versioned changes. This file records what is done, what is open and what should happen next.

## Maintenance Rule

For every major project step, check and update these files when relevant:

```text
CHANGELOG.md
PROJECT_STATUS.md
README.md
ROADMAP.md
```

Short rule:

```text
CHANGELOG = what changed in a versioned way
PROJECT_STATUS = what is done, what is open, what comes next
README = what new visitors see first
ROADMAP = strategic direction and priorities
```

## Current Strategic Direction

JARVIS has moved from an industrial-first assistant toward a broader local-first Windows AI operator.

The current roadmap priority is:

```text
B7 Everyday Operator Foundation
B7 Product Hardening
B8 SkillCompat
B9 IndustrialPlugin
B10 Platform Expansion
```

B7 foundation is functionally complete. B10 Foundation Wave is merged, but product hardening remains open. B8 execution hardening and B10 follow-up hardening are the next implementation focus areas; B9 remains a planned specialist plugin track.

The public-facing product promise is:

> A local-first Windows AI operator that helps you talk to your PC, dictate anywhere, understand your documents, research with sources, automate safe actions and keep your data private.

## Repository Status

| Area | Status | Notes |
|---|---:|---|
| Default branch | clean | `main` is the active strategic branch |
| Open pull requests | clean | Open PR count should stay low; large related roadmap steps are bundled |
| README | current | Repositioned around B7 Foundation Complete, Desktop App Wrapper and Installer Candidate |
| ROADMAP | current | B7/B8/B9 plus B10 Foundation Wave and follow-ups are documented |
| Documentation index | current | `docs/README.md` links B7 docs, desktop wrapper and Windows installer candidate |
| Desktop wrapper | prototype complete | Python launcher, optional pywebview, browser fallback and PyInstaller spec |
| Installer candidate | in progress | Inno Setup script, build script and signing helper are staged |
| Main folder READMEs | current | `backend/`, `frontend/`, `scripts/`, `config/` and `tests/` have README entrypoints |
| Ecosystem references | current | OpenJarvis, isair/jarvis, Open Interpreter and AnythingLLM are linked with clean-room adoption rules |
| Credential / Permission Vault | present | MVP foundation is in `main` |

## Completed Foundation

| Block | Status | Notes |
|---|---:|---|
| B1 Foundation | complete | Local state, data model, AuditLog and AgentRegistry foundation |
| B2 Agent System | complete | ToolRegistry, RiskLevels, ConfirmationFlow, schema validation and DiagAgent |
| B3 WorkAgent + Knowledge | complete | SAP, Mail, LNW, FSM, VDE, DGUV, cost logic and knowledge chunks; now treated as specialist capability, not the main public positioning |
| B4 DiagCenter 2.0 + Security | complete | Log analysis, fix mapping and WindowsAllowlist concept |
| B5 Dashboard + UI | complete | HUD, UI pages, voice surfaces and mic default off principle |
| B6 Installer + QA | complete | Windows installer, repair flow, release and QA foundation |
| B7 Everyday Operator | foundation complete | Mass-user foundation exists; product hardening continues |
| B10 Platform Expansion | foundation complete | All ten B10 subtracks have foundation APIs/UI/docs; follow-up hardening remains open |

## B7 Product Hardening

Status: active

Goal:

```text
Keep HTML/TypeScript/FastAPI, but make JARVIS feel like a normal Windows application.
```

Current hardening work:

| Workstream | Status |
|---|---:|
| Desktop App Wrapper | prototype complete |
| `START_JARVIS_APP.bat` entrypoint | complete |
| `jarvis-app` CLI entrypoint | complete |
| Optional `pywebview` desktop window | complete |
| Browser fallback | complete |
| PyInstaller spec | complete |
| One-click installer candidate | in progress |
| Inno Setup script | in progress |
| Code signing helper | in progress |
| Tray icon UX | planned |
| Release artifact workflow | complete |

Hardening documents:

```text
docs/desktop-app-wrapper.md
docs/windows-installer-candidate.md
```

## B7 Everyday Operator Completion

Status: foundation complete

Goal:

```text
Install JARVIS. Complete first-run setup. Dictate anywhere. Ask local documents. Research with sources. Draft safely. Approve actions. Control memory.
```

B7 documentation:

```text
docs/b7-completion.md
docs/b7-release-notes.md
docs/b7-smoke-test.md
docs/b7-release-checklist.md
```

## Active Roadmap

### B8 SkillCompat

Status: started, next strategic phase after B7 product hardening

Goal:

```text
Load and execute agentskills.io-style skills through JARVIS with manifest validation, sandboxing, RiskLevel mapping, ConfirmationFlow and AuditLog.
```

Current foundation:

```text
B8 Manifest Registry slice started: Pydantic manifest models, permission-to-RiskLevel mapping, local installed skill registry, read-only compat API, SkillInstalled AuditLog event and DiagCenter malformed-manifest health checks.
```

### B9 IndustrialPlugin

Status: planned, third priority

Goal:

```text
Create jarvis-industrial-de as a specialist industrial skill pack and JARVIS-native plugin.
```

### B10 Platform Expansion

Status: foundation complete, follow-up hardening open

Goal:

```text
Turn JARVIS from a strong Windows assistant into a consumer platform with free model choice, MCP, Computer Use, visible permissions, proactivity, mobile companion, marketplace, installer and launch package.
```

Current foundation:

```text
B10 Foundation Wave is merged: providers/local models, permission profiles, MCP registry/client, Computer Use wrapper, proactivity queue, mobile token bridge, Doctor/Wizard, Skill Marketplace and landing/mobile UI foundations. This is not a product-complete B10 release; remaining hardening is tracked in docs/b10-platform-expansion.md.
```

Main document:

```text
docs/b10-platform-expansion.md
```

## Recently Completed

| Item | Result |
|---|---|
| PR #102 First Run Backend Foundation | merged into `main` |
| PR #103 First Run Wizard UI Shell | merged into `main` |
| PR #104 First Run Readiness | merged into `main` |
| PR #105 Dictate Anywhere Foundation | merged into `main` |
| PR #106 Whisper Capture | merged into `main` |
| PR #107 Browser Recording, Hotkey Plan and Insert Plans | merged into `main` |
| PR #108 Local Document Chat Foundation | merged into `main` |
| PR #109 Browser Research Source Capture | merged into `main` |
| PR #110 Approval Center Foundation | merged into `main` |
| PR #111 B10 Platform Expansion roadmap | merged into `main` |
| PR #112 Memory Control Center Foundation | merged into `main` |
| PR #113 Friendly DiagCenter Messages | merged into `main` |
| PR #114 Global Dictation Hotkey Prototype | merged into `main` |
| PR #115 Dictation Insert Plan Approvals | merged into `main` |
| PR #116 B7 Completion Bundle | merged into `main` |
| PR #117 B7 Hardening Documentation | merged into `main` |
| PR #118 Desktop App Wrapper Prototype | merged into `main` |
| PR #120 Release installer artifact workflow | merged into `main` |
| PR #121 B8 SkillCompat manifest registry | merged into `main` |
| PR #122 B8 DiagCenter manifest health check | merged into `main` |
| PR #123 B10 Foundation Wave | merged into `main`; follow-up CI/Wizard stabilization required |

## Risks

| Risk | Assessment | Mitigation |
|---|---|---|
| Product still feels too technical | low | Desktop wrapper and installer candidate remove most direct browser/localhost friction |
| Setup friction blocks adoption | medium | Inno Setup candidate exists; clean-machine test still required |
| Code signing not actually available | medium | Signing helper exists, but a real certificate is required before claiming signed release |
| Installer icon missing | low | `installer/assets/README.md` documents required `jarvis.ico` before public release |
| Desktop packaging gets brittle | medium | Keep browser fallback and document PyInstaller separately |
| Old industrial positioning confuses new users | medium | Keep industrial features as B9 specialist plugin path |
| Voice and dictation reliability | medium | Push-to-talk baseline, browser recording, Whisper draft review and hotkey signal bridge are implemented; real OS hook is still a skeleton |
| User trust in automation | medium | Approval Center is connected to dictation insert plans; clipboard executor requires approved status |
| Memory feels creepy | low | Memory Control Center exposes overview, manual add, delete and export foundation |
| Document answer quality | medium | Initial keyword retrieval works; vector search and page citations are future layers |

## Next Best Step

First:

```text
fix: stabilize B10 wizard routes and restore Python CI
```

Then:

```text
feat: continue B8 M2 Sandbox Execution + ConfirmationFlow, or start B10 hardening for the highest-risk foundation gaps
```

## Quality Gate for Future Work

Before any future PR or direct commit, check:

```text
1. Does this support a documented roadmap block?
2. Does it preserve RiskLevels, ConfirmationFlow, AuditLog and WindowsAllowlist?
3. Does it make the product easier for normal Windows users or expand the ecosystem safely?
4. Are docs updated if user-visible behavior changed?
5. Are tests or smoke checks defined for the new behavior?
```
