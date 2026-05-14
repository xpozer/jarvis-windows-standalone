# JARVIS Roadmap

JARVIS is a modular Windows-standalone assistant for local-first everyday work and safe personal automation. The roadmap is organized into production blocks. Every new block must preserve the core identity: AgentRegistry, ToolRegistry with RiskLevels, ConfirmationFlow, AuditLog, DiagCenter 2.0 and WindowsAllowlist.

Assumption: the project context describes v17 FINAL / B6.5.1 as the current strategic baseline. Later repository build numbers may continue the same block model.

## Strategic Priority Shift

JARVIS must move from a niche industrial assistant toward a mass-usable local Windows operator.

The new priority order is:

1. **B7 Everyday Operator**: mass adoption layer for normal Windows users.
2. **B8 SkillCompat**: ecosystem compatibility and community skill growth.
3. **B9 IndustrialPlugin**: specialized industrial credibility and domain depth.
4. **B10 Platform Expansion**: consumer platform layer with multi-provider brain, MCP, Computer Use, mobile companion, installer and launch package.

The industrial use case stays important, but it moves behind the broader everyday product layer. The first public value proposition must be understandable without SAP, VDE, DGUV or industrial planning knowledge.

## Product North Star

JARVIS should become:

> A local-first Windows AI operator that helps you talk to your PC, dictate anywhere, understand your documents, research with sources, automate safe actions and keep your data private.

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

SAP, Mail, LNW, FSM, VDE, DGUV, cost logic and source-based knowledge chunks. This remains a strong niche module but is no longer the primary mass-market positioning.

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

## Goal and Strategic Lever

B7 turns JARVIS into a local-first everyday Windows operator for non-developers.

Strategic lever: broad user value before ecosystem expansion. A normal Windows user should install JARVIS, speak to it, dictate into any app, drag in a document, ask questions, research with sources and approve safe actions without understanding Python, Node, Ollama, ports or developer tooling.

B7 is the new top priority because most users do not need an industrial plugin first. They need a private assistant that helps with daily PC work.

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

B7 must solve these jobs before anything else:

1. **Dictate anywhere**: press a hotkey, speak, insert text into any active app.
2. **Understand documents locally**: drop PDFs, Word, Excel, images or folders and ask questions.
3. **Research with sources**: run browser research, summarize findings and cite sources.
4. **Find and explain files**: search local files, summarize them and show where answers came from.
5. **Draft everyday text**: emails, messages, notes, summaries and checklists.
6. **Plan small tasks**: reminders, checklists, follow-up lists and daily plans.
7. **Execute safe actions**: read-only by default, draft before write, approval before side effects.
8. **Remember with control**: user-visible memory with edit, delete and forget controls.

## Scope

In scope:

- one-click Windows onboarding
- first-run setup wizard
- model/provider selection with plain language explanations
- microphone test and push-to-talk setup
- global dictation hotkey
- insert dictated text into active application
- local document ingestion for PDF, DOCX, TXT, Markdown, CSV and XLSX
- OCR-ready image ingestion as optional extension
- local workspace chat with source references
- browser research workflow with citations
- personal memory viewer/editor/delete
- safe action center for pending approvals
- clear everyday dashboard cards
- beginner-friendly diagnostics and repair
- telemetry-off default

Out of scope for B7:

- SAP workflows
- VDE/DGUV industrial specialization
- agentskills.io catalog compatibility
- OpenJarvis plugin distribution
- direct write actions without review
- always-on microphone
- cloud-only setup
- enterprise device management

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

## Risks with Mitigation

| Risk | Impact | Mitigation |
|---|---:|---|
| Setup remains too technical | High | First-run wizard, plain language provider setup, no CLI required |
| Dictation unreliable | High | push-to-talk baseline, audio device test, fallback engine, clear error messages |
| Users fear automation | High | read/draft/execute model, visible approvals, no hidden actions |
| Local document ingestion leaks data | High | local-only default, source visibility, no external upload unless explicitly enabled |
| Browser research gives weak sources | Medium | source-first output, browser citations, confidence warnings |
| Memory feels creepy | High | opt-in save, memory viewer, edit/delete/forget controls |
| Performance is poor on normal PCs | High | small-model mode, queued indexing, file size limits, progress UI |
| UI still feels like a developer tool | Medium | everyday language, task cards, fewer internal terms in main views |

## Acceptance Criteria

B7 is done when a normal Windows user can:

- install JARVIS through a single visible setup path
- complete first-run setup without opening a terminal
- test microphone and push-to-talk
- dictate text into at least three common apps through a global hotkey
- add a local folder or document collection
- ask questions about documents and see source references
- run a browser research task and receive cited results
- create an email/message draft without sending it
- see pending approvals in one place
- approve or reject a medium-risk action
- view, edit and delete saved memory items
- run diagnostics and understand the next step in plain language
- use JARVIS with telemetry off by default

## Milestones

### M1: First-Run and Everyday Positioning

Estimated effort: 10 person-days

- [ ] Replace industrial-first product copy with everyday operator copy.
- [ ] Add first-run wizard screen.
- [ ] Add setup path: local model, cloud model or hybrid.
- [ ] Add plain language provider descriptions.
- [ ] Add microphone test panel.
- [ ] Add workspace folder picker.
- [ ] Add privacy summary page.
- [ ] Add everyday dashboard cards: Dictate, Documents, Research, Draft, Tasks, Approvals.
- [ ] Add beginner-friendly DiagCenter messages.
- [ ] Add smoke test for first-run state.

### M2: Dictation Anywhere and Local Documents

Estimated effort: 16 person-days

- [ ] Add global push-to-talk hotkey.
- [ ] Add dictation pipeline with visible recording state.
- [ ] Add active-app text insertion tool with medium-risk policy if needed.
- [ ] Add clipboard fallback for text insertion.
- [ ] Add dictation correction prompt.
- [ ] Add PDF ingestion.
- [ ] Add DOCX ingestion.
- [ ] Add TXT and Markdown ingestion.
- [ ] Add CSV and XLSX ingestion.
- [ ] Add source-linked local document chat.
- [ ] Add file size and indexing progress UI.
- [ ] Add document forget/delete controls.

### M3: Research, Safe Actions and Memory Control

Estimated effort: 18 person-days

- [ ] Add browser research workflow with citations.
- [ ] Add research result confidence markers.
- [ ] Add draft writer for email, messages and notes.
- [ ] Add approval center page for pending actions.
- [ ] Add read/draft/execute language to UI.
- [ ] Add personal memory viewer.
- [ ] Add memory edit/delete/forget controls.
- [ ] Add daily task planner.
- [ ] Add exportable activity summary.
- [ ] Add AuditLog user-facing explanation.
- [ ] Add B7 onboarding documentation.
- [ ] Add release smoke test for everyday user flow.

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

- [ ] Add Pydantic models for skill manifests.
- [ ] Add schema version compatibility check.
- [ ] Add source metadata: catalog, URL, checksum, installed_at.
- [ ] Add permission-to-RiskLevel mapper.
- [ ] Add local skill registry storage.
- [ ] Add read-only API for installed skills.
- [ ] Add AuditLog event `SkillInstalled`.
- [ ] Add DiagCenter malformed-manifest check.
- [ ] Add tests for valid and invalid manifests.
- [ ] Add contributor documentation for manifests.

### M2: Sandbox Execution and ConfirmationFlow

Estimated effort: 12 person-days

- [ ] Implement subprocess execution wrapper.
- [ ] Add timeout enforcement.
- [ ] Add stdout and stderr capture limits.
- [ ] Add filesystem allowlist validation.
- [ ] Add environment sanitization.
- [ ] Block shell execution by default.
- [ ] Add network-disabled default policy.
- [ ] Integrate RiskLevels with ConfirmationFlow.
- [ ] Add AuditLog events `SkillExecuted` and `SkillFailed`.
- [ ] Add tests for timeout, denied path and confirmation requirement.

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
