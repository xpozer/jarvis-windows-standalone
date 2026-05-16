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

1. **Dictate anywhere**: hotkey signal bridge, browser recording, Whisper draft flow and approved clipboard executor.
2. **Understand documents locally**: upload local documents and ask source-linked questions.
3. **Research with sources**: run browser research, capture sources and keep local history.
4. **Draft everyday text**: dictation drafts and safe insert plans.
5. **Execute safe actions**: approval before side effects, clipboard executor only after approval.
6. **Remember with control**: visible memory with add, delete and export controls.
7. **Understand issues**: friendly diagnostics with next steps and repair hints.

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

| Existing block | Dependency | Usage in B7 |
|---|---|---|
| B1 | AgentRegistry | Everyday roles: DictationAgent, DocumentAgent, ResearchAgent, TaskAgent |
| B1 | AuditLog | Records dictation insertion, document indexing, research and approvals |
| B2 | ToolRegistry | Everyday actions are still governed tools |
| B2 | RiskLevels | read/draft/execute model for normal users |
| B2 | ConfirmationFlow | Any write, send, click or file change requires approval |
| B3 | Knowledge | Reframed as Local Documents and Personal Library |
| B4 | DiagCenter 2.0 | Friendly diagnostics and one-click repair hints |
| B4 | WindowsAllowlist | Document folders and output folders stay scoped |
| B5 | UI | Everyday dashboard replaces industrial-first positioning |
| B6 | Installer + QA | One-click onboarding and smoke-tested release packaging |

## Remaining Risks with Mitigation

| Risk | Impact | Mitigation |
|---|---:|---|
| Setup remains too technical | High | Product hardening should prioritize signed installer and release ZIP validation |
| Real hotkey still skeleton-only | Medium | Implement native tray runner after foundation if B7 hardening is prioritized |
| Users fear automation | Medium | Direct insert remains disabled; approved clipboard executor is review-first |
| Local document retrieval is basic | Medium | Add vector search and richer citations in product hardening |
| Browser research gives weak sources | Medium | Add full-page extraction and source scoring later |
| Memory feels creepy | Low | Memory Control Center exposes overview, add, delete and export |
| UI still feels like a developer tool | Medium | B10 installer and onboarding track should polish consumer UX |

## Acceptance Criteria Status

B7 foundation acceptance status:

- [x] complete first-run setup without opening a terminal, foundation shell available
- [x] test microphone and push-to-talk state, foundation available
- [x] create dictation drafts from browser recording or upload
- [x] create insert plan from dictated text
- [x] link insert plan to Approval Center
- [x] execute approved clipboard path without direct app typing
- [x] add local document collection through upload foundation
- [x] ask questions about documents and see source references
- [x] run browser research task and receive captured sources
- [x] see pending approvals in one place
- [x] approve or reject a medium-risk action
- [x] view, add, delete and export memory items
- [x] run diagnostics and understand next steps in plain language

Remaining product hardening:

- [ ] signed one-click installer
- [ ] real OS-level global hotkey
- [ ] full clean-machine release QA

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

## Goal and Strategic Lever

B8 makes JARVIS compatible with agentskills.io-style skills without copying external code. JARVIS loads, validates, installs, sandboxes, executes, audits and revokes skills through its own local runtime.

Strategic lever: once B7 gives JARVIS mass-user value, B8 expands it through community skills and interface compatibility with ecosystems such as Hermes Agent and OpenClaw.

## Scope

In scope:

- agentskills.io-compatible manifest parsing
- manifest schema validation through Pydantic
- local skill registry
- permission-to-RiskLevel mapping
- skill installation from local folder or GitHub source URL
- subprocess sandbox execution
- timeout and output-size limits
- WindowsAllowlist filesystem boundary
- ConfirmationFlow for medium and high-risk skills
- AuditLog events for install, execution, failure and revocation
- DiagCenter health checks for installed skills
- rollback to previous installed skill versions
- GitHub Actions workflow for community skill validation

Out of scope:

- copying OpenJarvis, Hermes Agent or OpenClaw code
- running untrusted skill code inside the FastAPI process
- shell access by default
- cloud-only skill execution
- automatic network access
- always-on microphone triggers

## Dependencies to B1 to B7

| Existing block | Dependency | Usage in B8 |
|---|---|---|
| B1 | AgentRegistry | Skills execute under explicit agent roles |
| B1 | AuditLog | Skill lifecycle events |
| B2 | ToolRegistry | Skills are exposed as governed tools |
| B2 | RiskLevels | Permission mapping drives risk |
| B2 | ConfirmationFlow | Required for medium/high risk skill actions |
| B3 | Knowledge | Read-only indexed lookup for compatible skills |
| B4 | DiagCenter 2.0 | Skill health checks and failure mapping |
| B4 | WindowsAllowlist | Filesystem boundary for sandbox execution |
| B5 | UI | Skill management and status views |
| B6 | QA | Skill validation workflow and release smoke tests |
| B7 | Everyday Operator | Mass-user workflows become extension points |

## Risks with Mitigation

| Risk | Impact | Mitigation |
|---|---:|---|
| Malicious skill exfiltrates data | High | Network disabled by default, explicit permission mapping, AuditLog |
| Privilege escalation | High | Subprocess isolation, non-admin execution, no raw shell by default |
| Resource exhaustion | Medium | Timeout, output limits, process termination, DiagCenter event |
| Filesystem abuse | High | WindowsAllowlist path validation before execution |
| Manifest lies about permissions | High | Static validation plus runtime capability enforcement |
| Skill catalog quality varies | Medium | Source metadata, checksum, smoke tests, revoke controls |
| Schema drift | Medium | Pinned schema version and compatibility tests |
| License ambiguity | Medium | No vendoring of third-party code without review |

## Acceptance Criteria

- A valid agentskills.io-style manifest installs successfully.
- Invalid manifests are rejected with stable error codes and human-readable reasons.
- Every installed skill stores id, version, source, checksum and status.
- Every declared permission maps to a JARVIS RiskLevel.
- Low-risk read-only skills run without confirmation.
- Medium and high-risk skills create ConfirmationFlow pending actions.
- Skill execution happens in a subprocess.
- Default timeout and output-size limits are enforced.
- Filesystem access is checked against WindowsAllowlist.
- AuditLog records `SkillInstalled`, `SkillExecuted`, `SkillFailed`, `SkillRevoked`.
- DiagCenter exposes skill health and latest failure reason.
- Revoked skills cannot run.
- Rollback switches the active version to a previous verified version.
- CI validates skill manifests under `src/skills/community/**`.

## Milestones

### M1: Manifest Registry and Permission Mapping

Estimated effort: 8 person-days

- [x] Add Pydantic models for skill manifests.
- [x] Add schema version compatibility check.
- [x] Add source metadata: catalog, URL, checksum, installed_at.
- [x] Add permission-to-RiskLevel mapper.
- [x] Add local skill registry storage.
- [x] Add read-only API for installed skills.
- [x] Add AuditLog event `SkillInstalled`.
- [x] Add DiagCenter malformed-manifest check.
- [x] Add tests for valid and invalid manifests.
- [x] Add contributor documentation for manifests.

### M2: Sandbox Execution and ConfirmationFlow

Estimated effort: 12 person-days

- [x] Implement subprocess execution wrapper for Python-compatible skills.
- [x] Add timeout enforcement.
- [x] Add stdout and stderr capture limits.
- [x] Add filesystem allowlist validation for the installed skill root and entrypoint.
- [x] Add environment sanitization.
- [x] Block shell execution by default (`shell=False`, Python runtime only).
- [x] Add network-disabled default policy metadata (`runtime.network` defaults false; OS-level network isolation still open).
- [x] Integrate RiskLevels with ConfirmationFlow for medium/high-risk execution.
- [x] Add AuditLog events `SkillExecuted` and `SkillFailed`.
- [x] Add tests for timeout, denied path and confirmation requirement.
- [ ] Add OS-level network isolation or documented offline runner boundary.
- [ ] Add execution status UI and retry/reporting hooks.

### M3: Catalog Integration, Revocation and CI

Estimated effort: 10 person-days

- [ ] Add install path for external compatible skill sources.
- [ ] Add checksum verification.
- [ ] Add revoke endpoint.
- [ ] Add rollback endpoint.
- [ ] Add AuditLog event `SkillRevoked`.
- [ ] Add skill health endpoint.
- [ ] Add GitHub Actions skill validation workflow.
- [ ] Add UI status card for installed skills.
- [ ] Add compatibility notes for Hermes Agent and OpenClaw.
- [ ] Add B8 release checklist.

## KPIs after Release

Measured 90 days after public B8 release:

| KPI | Target |
|---|---:|
| GitHub stars | +250 |
| Forks | +40 |
| External contributors | 8 |
| Community skill PRs | 20 |
| Validated skill manifests | 50 |
| Skill installs | 500 |
| Skill execution success rate | >95% |
| Critical skill execution incidents | 0 |
| Documentation page visits | +1,500 |

---

# B9 IndustrialPlugin: OpenJarvis Skill Pack + JARVIS Native Plugin

## Goal and Strategic Lever

B9 creates a separate repository, `jarvis-industrial-de`, distributed as both an OpenJarvis-compatible skill pack and a JARVIS-native plugin.

Strategic lever: after JARVIS has a broad everyday operator layer and a skill compatibility layer, the industrial plugin demonstrates serious domain depth and creates a niche moat without limiting the main product positioning.

## Scope

In scope:

- separate plugin repository structure
- dual distribution: OpenJarvis skill pack and JARVIS-native plugin
- five initial industrial modules:
  - `vde-lookup`
  - `sap-offer-builder`
  - `lnw-generator`
  - `cable-calc`
  - `im-quizmaster`
- agentskills.io-compatible manifests
- German and English localization
- compliance-safe norm metadata index
- source references to VDE Verlag, Beuth and DGUV
- update mechanism for norm indices
- smoke tests for all modules
- contributor guide for industrial skills

Out of scope:

- protected VDE, DIN, Beuth or DGUV text in code or fixtures
- legal advice
- direct SAP writes without explicit user approval
- automatic LNW submission or signing
- OpenJarvis code distribution
- cloud API requirement
- customer-specific sample data

## Dependencies to B1 to B8

| Existing block | Dependency | Usage in B9 |
|---|---|---|
| B1 | AgentRegistry | WorkAgent and learning-agent roles |
| B1 | AuditLog | Native plugin execution trace |
| B2 | ToolRegistry | Skills register as governed tools |
| B2 | RiskLevels | Low/medium risk per industrial module |
| B2 | ConfirmationFlow | SAP and LNW draft review before use |
| B3 | WorkAgent + Knowledge | Industrial domain context |
| B4 | DiagCenter | Plugin and norm index health |
| B4 | WindowsAllowlist | Local source and output restrictions |
| B5 | UI | Skill result and review cards |
| B6 | Installer + QA | Plugin install and smoke tests |
| B7 | Everyday Operator | Main user experience and onboarding |
| B8 | SkillCompat | Manifest compatibility and skill validation |

## Risks with Mitigation

| Risk | Impact | Mitigation |
|---|---:|---|
| Norm copyright violation | High | Store only metadata, source references and user-created summaries |
| Wrong electrical recommendation | High | Show assumptions, sources, calculation details and review warning |
| SAP draft used as final offer | Medium | Medium RiskLevel, draft-only wording, review required |
| LNW draft has wrong scope | Medium | Required input validation and missing-field warnings |
| German-only reach limitation | Medium | German-first outputs with English metadata/docs |
| Plugin compatibility drift | Medium | Schema versioning and CI validation |
| User assumes legal compliance | High | Compliance disclaimers in docs and outputs |

## Acceptance Criteria

- Separate `jarvis-industrial-de` repository structure is documented.
- Five initial skill manifests are valid.
- Each skill has German and English metadata.
- Each skill declares inputs, outputs, permissions, examples and RiskLevel.
- No protected norm text appears in code, tests, examples or fixtures.
- Norm index contains metadata and source references only.
- OpenJarvis-compatible skill pack installation is documented.
- JARVIS-native plugin installation is documented.
- All five skills pass smoke tests.
- SAP and LNW modules generate drafts only.
- Cable calculation shows assumptions, formulas and units.
- IM Quizmaster supports BwHa, MIKP, ZIB and NTG.
- Compliance notice appears in README and generated outputs.

## Milestones

### M1: Plugin Repository Foundation

Estimated effort: 7 person-days

- [ ] Create repository `jarvis-industrial-de`.
- [ ] Add MIT license, NOTICE, SECURITY and CONTRIBUTING.
- [ ] Add README explaining dual distribution.
- [ ] Add OpenJarvis skill-pack folder.
- [ ] Add JARVIS-native plugin folder.
- [ ] Add shared manifest schema folder.
- [ ] Add localization folder for `de` and `en`.
- [ ] Add compliance policy.
- [ ] Add CI workflow for manifest validation.
- [ ] Add smoke test runner.

### M2: Initial Industrial Modules

Estimated effort: 14 person-days

- [ ] Implement `vde-lookup` manifest and handler stub.
- [ ] Implement `sap-offer-builder` manifest and draft contract.
- [ ] Implement `lnw-generator` manifest and draft contract.
- [ ] Implement `cable-calc` manifest and calculation contract.
- [ ] Implement `im-quizmaster` manifest and quiz contract.
- [ ] Add examples for all modules.
- [ ] Add localization for all modules.
- [ ] Add norm index metadata format.
- [ ] Add protected-text absence tests.
- [ ] Add RiskLevel mapping tests.

### M3: Distribution, Docs and Launch

Estimated effort: 9 person-days

- [ ] Add OpenJarvis installation instructions.
- [ ] Add JARVIS-native installation instructions.
- [ ] Add compatibility matrix.
- [ ] Add release package script.
- [ ] Add GitHub Pages landing page.
- [ ] Add launch plan.
- [ ] Add OpenJarvis Discussion draft.
- [ ] Add plugin download metric plan.
- [ ] Add issue templates for skill contributors.
- [ ] Publish first public release.

## KPIs after Release

Measured 90 days after public B9 release:

| KPI | Target |
|---|---:|
| Stars on `jarvis-industrial-de` | 250 |
| Forks | 40 |
| External contributors | 8 |
| Skill installs | 500 |
| Plugin downloads | 750 |
| OpenJarvis discussion engagement | 50 replies/reactions |
| Community skill submissions | 15 |
| LinkedIn impressions | 20,000 |
| Reddit comments | 100 |
| HN Show comments | 30 |
| Critical compliance issues | 0 |

---

# B10 Platform Expansion: From Tool to Platform

## Goal and Strategic Lever

B10 is the post-B7/B8/B9 consumer platform expansion. It keeps Windows-only scope for now, but opens backend, frontend and installer toward the private user market.

Strategic lever: after the Everyday Operator foundation exists, JARVIS needs broader platform capabilities that users already expect from PyGPT, Jan, LM Studio, OpenClaw, Leon, Hermes, Open WebUI and AnythingLLM style products.

Full specification:

```text
docs/b10-platform-expansion.md
```

## Scope

B10 contains ten subtracks:

1. **B10.1 Multi-Provider Brain**: provider adapters for cloud and local models, ModelRouter, per-agent model choice, encrypted API keys and fallback chain.
2. **B10.2 Local Models as Default**: Ollama auto-detection, onboarding model picker, hardware check, local embeddings and Privacy Mode.
3. **B10.3 MCP as Standard Tool Layer**: MCP client in ToolRegistry, MCP server configuration UI, auto-discovery and RiskLevel mapping.
4. **B10.4 Computer Use**: ComputerAgent with screenshot, click, type, scroll and hotkey tools, protected by permission prompts.
5. **B10.5 Visible Permission Model**: dashboard prompts, RiskBadges, permission history, default profiles and emergency stop button.
6. **B10.6 Proactivity**: ProactiveAgent with time, event and threshold triggers, briefings and nudges.
7. **B10.7 Mobile Companion**: token-auth API, mobile PWA, secure bridge, offline queue and push notifications.
8. **B10.8 Onboarding and Installer**: single `.exe`, wizard, auto-update and Doctor Tool replacing script sprawl.
9. **B10.9 Skill Marketplace**: skill format, drag-and-drop ZIP loader, GitHub registry source, browser UI and sandbox.
10. **B10.10 Marketing Foundation**: landing page, demo video, comparison table, posting plan and community channels.

## Recommended Order

1. B10.5 Permissions foundation
2. B10.1 Multi-Provider and B10.2 Local Models in parallel
3. B10.3 MCP Client
4. B10.8 Installer and Onboarding
5. B10.6 Proactivity
6. B10.7 Mobile PWA
7. B10.4 Computer Use
8. B10.9 Skill Marketplace
9. B10.10 Marketing Launch

## Boundaries

B10 does not include:

- Mac support
- Linux support
- own LLM training
- voice cloning
- multi-user administration

JARVIS stays single-user and Windows-only for this block.

## Definition of Done

B10 is done when:

- a non-technical user installs JARVIS through one installer
- the user chooses Privacy Mode in the wizard
- the user has a working assistant with an Ollama model after five minutes
- calendar integration and Telegram or Mobile bridge are available
- a power user can enable cloud model, MCP server, Computer Use and a marketplace skill in the same installation
- landing page is live
- demo video is online
- Show HN post is prepared

---

# B12 All-Day Assistant: Hardening and Polish

> Strategic note: B11 (Daily Life Layer) has been delivered as a foundation. B12 is the hardening layer that turns foundation APIs into a product a normal user can rely on every day.

## Goal

A non-technical Windows user opens JARVIS and uses it all day without:
- reading documentation
- opening a terminal
- knowing what MCP or pyautogui means
- worrying about their data

## Why B12 and not more B10 subtracks

B10 delivered platform breadth. B11 delivered daily-life APIs. B12 focuses on depth, reliability and UX polish — the difference between "it exists" and "I use it every day".

## Milestones

### M1: Daily Home + Today Briefing UI
**Goal:** Replace the current chat-first landing page with a "Today" view.
**User value:** First screen shows: greeting, today's tasks, email count, active focus session, pending approvals, and one quick-action bar.
**Tasks:**
- [ ] `DailyHomePanel.tsx` — Today view component
- [ ] Wire `GET /api/briefing/today` into frontend home
- [ ] Quick-action bar: Start Focus, Capture, Emergency Stop
- [ ] Pending approval badge in header
**Acceptance:** A new user opening JARVIS sees their day at a glance without navigating.
**Risk:** UI churn if Today data sources are unreliable — mitigate with graceful empty states.
**Tests:** Smoke test with empty data, populated data, and missing email config.

### M2: Workspace / Life Areas
**Goal:** JARVIS can switch between Work, Private, Learning and Project contexts.
**User value:** Work chat stays separate from personal notes. Each workspace has its own memory, tools and document collection.
**Tasks:**
- [x] Workspace selector in sidebar (reuse existing `/workspaces` route)
- [ ] Per-workspace memory scope (tag all facts with workspace_id)
- [x] Per-workspace document collection filter for Document Chat ingest/search.
- [ ] Workspace-specific tool permissions (read/write/full per workspace)
- [ ] Default workspace set in first-run wizard
**Acceptance:** Switching workspace changes memory context and available documents.
**Risk:** Memory migration for existing users.
**Dependencies:** B7 Memory Control Center, existing workspaces route.

### M3: Memory Kernel 2.0 — Scopes + Explainability
**Goal:** Memory has scopes (user/workspace/session/agent/run), sources, confidence and "why was this remembered?"
**User value:** Users trust memory because they can see where it came from and delete specific entries.
**Tasks:**
- [ ] Add `scope` field: user | workspace | session | agent | run
- [ ] Add `source` field: who/what created this memory entry
- [ ] Add `confidence` field: 0.0–1.0
- [ ] Add `why` field: brief reason for creation
- [ ] Memory Control Center UI shows scope + source + why
- [ ] Memory export includes all fields
- [ ] Memory-Off toggle per workspace
**Acceptance:** Every memory entry shows: what, when, why, from which scope, with what confidence.
**Risk:** Backward compatibility with existing memory.json entries.
**Dependencies:** B7 Memory Control Center, Mem0/Letta patterns (clean-room).

### M4: Open Loop Radar + Smart Proactivity
**Goal:** JARVIS surfaces things that need attention without nagging.
**User value:** Overdue tasks, unanswered follow-ups, open loops, and time-triggered nudges appear at the right time with the right priority.
**Tasks:**
- [ ] Open Loop Radar service: scans tasks, reminders, contacts follow-ups, open_loops.json
- [ ] Quiet hours config (no nudges 22:00–08:00)
- [ ] DND integration: suppress nudges during focus sessions
- [ ] "Nudge, don't nag" UX: max 3 nudges per day per category
- [ ] Radar dashboard widget
- [ ] Background scheduler for proactive_agent (APScheduler or asyncio)
**Acceptance:** JARVIS sends ≤3 relevant nudges per day, respects quiet hours and focus mode.
**Risk:** Notification fatigue. Mitigate with strict limits and easy snooze.
**Dependencies:** B11.5 Focus Mode (DND flag), B11.4 Capture, B10.6 Proactive triggers.

### M5: Voice — Always Available, Privacy-Safe
**Goal:** Voice works globally via push-to-talk hotkey, with TTS responses, clear status indicators and no always-on mic.
**User value:** Users can talk to JARVIS from any Windows app without switching windows.
**Tasks:**
- [ ] Implement real OS-level global hotkey (replace skeleton with pywin32 or keyboard lib)
- [ ] Tray icon shows mic state: idle / listening / processing
- [ ] TTS response optional (toggle in settings)
- [ ] Voice status in main UI header
- [ ] Microphone permission requested only on first use
- [ ] Voice session logged to audit log
**Acceptance:** User presses hotkey in any app → JARVIS listens → responds → tray icon returns to idle.
**Risk:** Global hotkey conflicts. Mitigate with configurable key binding.
**Dependencies:** B7 dictation foundation, existing voice route, TTS service.

### M6: Communication Drafts — Email + Calendar, Approval-Gated
**Goal:** JARVIS drafts emails and calendar events, shows them for review, and sends only after explicit approval.
**User value:** "Draft a reply to the last email from Müller" → JARVIS composes → user approves → sent.
**Tasks:**
- [ ] Email draft agent: uses email_service + LLM to compose replies
- [ ] Calendar event draft (ICS format, no auto-send)
- [ ] Draft review UI in Approval Center
- [ ] Email send only after approval (risk: medium)
- [ ] Calendar create only after approval (risk: medium)
- [ ] Contact memory integration: draft uses contact notes
**Acceptance:** No email or calendar event is sent without explicit user approval in the Approval Center.
**Risk:** LLM-generated drafts sent incorrectly. Mitigate with mandatory approval gate.
**Dependencies:** B11.1 Email, B11.3 Contacts, B7 Approval Center.

### M7: Mobile Companion — Push + QR Pairing
**Goal:** Mobile companion works with push notifications, QR pairing and HTTPS on LAN.
**User value:** User gets a push notification on their phone when a focus session ends or a briefing is ready.
**Tasks:**
- [ ] QR code pairing: generate QR with IP + token on desktop
- [ ] Web Push API integration (service worker in mobile.html)
- [ ] HTTPS with mkcert for LAN (documented setup)
- [ ] Offline queue: IndexedDB buffer for when backend is unreachable
- [ ] Approval on mobile: approve/reject pending actions from phone
**Acceptance:** User scans QR on phone → connected → receives push notification → can approve actions.
**Risk:** LAN HTTPS setup is still a developer task for most users.
**Dependencies:** B10.7 Mobile foundation, B7 Approval Center.

### M8: Computer Use Safety Hardening
**Goal:** Computer Use is safe enough for power users with clear confirmation UI.
**User value:** "Click the Save button in Excel" works, but JARVIS shows exactly what it will do before acting.
**Tasks:**
- [ ] WindowsAllowlist for Computer Use: only allowed windows can receive clicks
- [ ] Per-action ConfirmationFlow UI (show screenshot + planned action before executing)
- [ ] ComputerAgent: plan multi-step sequences (click, type, verify)
- [ ] pyautogui added to optional deps in pyproject.toml
- [ ] Computer Use log visible in Audit Log
**Acceptance:** Every click/type/hotkey shows a preview dialog before executing.
**Risk:** ConfirmationFlow adds friction — acceptable tradeoff for safety.
**Dependencies:** B10.4 Computer Use foundation, B2 ConfirmationFlow.

### M9: Tool / MCP Trust Center
**Goal:** Users can import, review, risk-level and enable/disable MCP servers and tools from a UI.
**User value:** "I want to add a filesystem MCP server" → user pastes URL → JARVIS tests it, shows available tools, assigns risk levels → user enables.
**Tasks:**
- [ ] MCP Trust Center UI page (list servers, add, ping, enable/disable, show tools + risk)
- [ ] MCP stdio transport (for local MCP servers, not just HTTP)
- [ ] Tool results shown in chat
- [ ] MCP tools auto-registered in ToolRegistry on startup
- [ ] Tool trust levels: trusted / untrusted / blocked
**Acceptance:** A non-developer can add an MCP server from a URL and see what it can do.
**Risk:** Malicious MCP servers. Mitigate with explicit enable step and risk review.
**Dependencies:** B10.3 MCP foundation.

### M10: Release / Onboarding Polish
**Goal:** A real Windows user downloads JARVIS.exe, runs it, completes first-run, and is productive in 5 minutes.
**User value:** Zero-friction first impression that builds trust.
**Tasks:**
- [ ] Inno Setup .exe build in CI (Windows runner)
- [ ] First-run wizard UI (multi-step frontend using first_run API)
- [ ] Auto-update notification in UI
- [ ] Tray icon (minimize to tray, show status)
- [ ] Clean-machine install test documented
- [ ] Signed .exe (code signing certificate required)
- [ ] README screenshots and demo GIF
**Acceptance:** New user on clean Windows 11 machine: download → install → complete wizard → first successful chat. Under 5 minutes.
**Risk:** Code signing requires a real certificate. Mitigate with unsigned release note.
**Dependencies:** B10.8 Installer foundation, B7 First-run wizard.

## Definition of Done for B12

B12 is done when:
- A non-technical user completes first-run in under 5 minutes on a clean machine
- The Today view shows meaningful data from day one
- Memory is visible, scopable and deletable per entry
- Voice push-to-talk works globally without a terminal
- Email drafts go through Approval Center before sending
- Mobile companion works over LAN with QR pairing
- Computer Use requires confirmation before every action
- MCP servers can be imported and trusted from a UI
- JARVIS .exe installs silently and auto-updates

## Recommended Order

1. M10 Release Polish (unblocks all user testing)
2. M1 Daily Home (first thing users see)
3. M5 Voice (highest daily-use value)
4. M3 Memory Kernel 2.0 (trust foundation)
5. M4 Open Loop Radar (proactivity without annoyance)
6. M2 Workspaces (context isolation)
7. M6 Communication Drafts (email workflows)
8. M8 Computer Use Safety (power user feature)
9. M9 MCP Trust Center (ecosystem)
10. M7 Mobile Push + QR (companion layer)
