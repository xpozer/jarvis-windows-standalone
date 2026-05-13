# JARVIS Roadmap

JARVIS is a modular Windows-standalone assistant for local-first industrial workflows. The roadmap is organized into production blocks. Every new block must preserve the core identity: AgentRegistry, ToolRegistry with RiskLevels, ConfirmationFlow, AuditLog, DiagCenter 2.0 and WindowsAllowlist.

Assumption: the project context describes v17 FINAL / B6.5.1 as the current strategic baseline. Later repository build numbers may continue the same block model.

## B1 Foundation

**Status:** Complete

Foundation for local-first state, 14 JSON stores, AuditLog and AgentRegistry.

## B2 Agent System

**Status:** Complete

ToolRegistry, RiskLevels, ConfirmationFlow, schema validation and DiagAgent.

## B3 WorkAgent + Knowledge

**Status:** Complete

SAP, Mail, LNW, FSM, VDE, DGUV, cost logic and source-based knowledge chunks.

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

# B7 SkillCompat: agentskills.io Compatibility Layer

## Goal and Strategic Lever

B7 makes JARVIS compatible with agentskills.io-style skills without copying external code. JARVIS loads, validates, installs, sandboxes, executes, audits and revokes skills through its own local runtime.

Strategic lever: use interface compatibility to reach existing skill ecosystems such as Hermes Agent and OpenClaw while keeping JARVIS-specific advantages: Role-based AgentRegistry, RiskLevels, ConfirmationFlow, AuditLog, DiagCenter 2.0 and WindowsAllowlist.

## Scope

In scope:

- agentskills.io-compatible manifest parsing.
- Manifest schema validation through Pydantic.
- Local skill registry.
- Permission-to-RiskLevel mapping.
- Skill installation from local folder or GitHub source URL.
- Subprocess sandbox execution.
- Timeout and output-size limits.
- WindowsAllowlist filesystem boundary.
- ConfirmationFlow for medium and high-risk skills.
- AuditLog events for install, execution, failure and revocation.
- DiagCenter health checks for installed skills.
- Rollback to previous installed skill versions.
- GitHub Actions workflow for community skill validation.

Out of scope:

- Copying OpenJarvis, Hermes Agent or OpenClaw code.
- Running untrusted skill code inside the FastAPI process.
- Shell access by default.
- Cloud-only skill execution.
- Automatic network access.
- Always-on microphone triggers.

## Dependencies to B1 to B6

| Existing block | Dependency | Usage in B7 |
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
- [ ] Add B7 release checklist.

## KPIs after Release

Measured 90 days after public B7 release:

| KPI | Target |
|---|---:|
| GitHub stars | +150 |
| Forks | +30 |
| External contributors | 5 |
| Community skill PRs | 10 |
| Validated skill manifests | 25 |
| Skill installs | 250 |
| Skill execution success rate | >95% |
| Critical skill execution incidents | 0 |
| Documentation page visits | +1,000 |

---

# B8 IndustrialPlugin: OpenJarvis Skill Pack + JARVIS Native Plugin

## Goal and Strategic Lever

B8 creates a separate repository, `jarvis-industrial-de`, distributed as both an OpenJarvis-compatible skill pack and a JARVIS-native plugin.

Strategic lever: reach the OpenJarvis and broader AI-agent community through domain-specific industrial skills without competing as a generic assistant platform and without copying OpenJarvis code.

## Scope

In scope:

- Separate plugin repository structure.
- Dual distribution: OpenJarvis skill pack and JARVIS-native plugin.
- Five initial industrial modules:
  - `vde-lookup`
  - `sap-offer-builder`
  - `lnw-generator`
  - `cable-calc`
  - `im-quizmaster`
- agentskills.io-compatible manifests.
- German and English localization.
- Compliance-safe norm metadata index.
- Source references to VDE Verlag, Beuth and DGUV.
- Update mechanism for norm indices.
- Smoke tests for all modules.
- Contributor guide for industrial skills.

Out of scope:

- Protected VDE, DIN, Beuth or DGUV text in code or fixtures.
- Legal advice.
- Direct SAP writes without explicit user approval.
- Automatic LNW submission or signing.
- OpenJarvis code distribution.
- Cloud API requirement.
- Customer-specific sample data.

## Dependencies to B1 to B6

| Existing block | Dependency | Usage in B8 |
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

Measured 90 days after public B8 release:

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
