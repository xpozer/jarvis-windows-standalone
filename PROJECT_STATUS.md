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
B7 Everyday Operator
B8 SkillCompat
B9 IndustrialPlugin
B10 Platform Expansion
```

The active implementation goal remains B7:

> Make JARVIS useful for a normal Windows user within the first 10 minutes.

B10 is documented as the later consumer platform expansion after B7/B8/B9.

The public-facing product promise is:

> A local-first Windows AI operator that helps you talk to your PC, dictate anywhere, understand your documents, research with sources, automate safe actions and keep your data private.

## Repository Status

| Area | Status | Notes |
|---|---:|---|
| Default branch | clean | `main` is the active strategic branch |
| Open pull requests | clean | Open PR count should stay low; large related B7 steps are bundled |
| README | current | Repositioned around Everyday Operator and mass-user value |
| ROADMAP | current | B7/B8/B9 plus B10 platform expansion are documented |
| Documentation index | current | `docs/README.md` links the main docs including B10 |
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

## Active Roadmap

### B7 Everyday Operator

Status: active implementation

Goal:

```text
Install JARVIS. Complete first-run setup. Dictate anywhere. Ask local documents. Research with sources. Draft safely. Approve actions. Control memory.
```

Core workstreams:

| Workstream | Priority | Status |
|---|---:|---:|
| First-run wizard | high | implemented foundation |
| Provider readiness | high | implemented foundation |
| Mic safety readiness | high | implemented foundation |
| Workspace readiness | high | implemented foundation |
| Dictate Anywhere state | high | implemented foundation |
| Whisper dictation capture | high | implemented foundation |
| Browser microphone recording | high | implemented foundation |
| Hotkey plan | high | implemented as planned state |
| Hotkey runner prototype | high | implemented foundation |
| Insert plan | high | implemented as plan, direct insertion disabled |
| Dictation insert plan approvals | high | implemented foundation |
| Local document ingestion | high | implemented foundation |
| Source-linked document chat | high | implemented foundation |
| Browser research with citations | high | implemented foundation |
| Research history | medium | implemented foundation |
| Approval Center | high | implemented foundation |
| Read / Draft / Execute UX language | high | partially implemented in B7 surfaces |
| Memory control center | high | implemented foundation |
| Friendly DiagCenter messages | high | implemented foundation |
| Native Windows tray hotkey runner | high | planned |

### B8 SkillCompat

Status: planned, second priority

Goal:

```text
Load and execute agentskills.io-style skills through JARVIS with manifest validation, sandboxing, RiskLevel mapping, ConfirmationFlow and AuditLog.
```

### B9 IndustrialPlugin

Status: planned, third priority

Goal:

```text
Create jarvis-industrial-de as a specialist industrial skill pack and JARVIS-native plugin.
```

### B10 Platform Expansion

Status: documented, later platform phase

Goal:

```text
Turn JARVIS from a strong Windows assistant into a consumer platform with free model choice, MCP, Computer Use, visible permissions, proactivity, mobile companion, marketplace, installer and launch package.
```

Main document:

```text
docs/b10-platform-expansion.md
```

## Current Documentation Map

| File | Purpose |
|---|---|
| `README.md` | public project front page |
| `ROADMAP.md` | strategic roadmap B1 to B10 |
| `CHANGELOG.md` | versioned changes |
| `PROJECT_STATUS.md` | current state and next steps |
| `COMPARISON.md` | comparison against OpenJarvis, isair/jarvis and Microsoft JARVIS |
| `LAUNCH.md` | 90-day launch plan |
| `NOTICE.md` | acknowledgments and license notes |
| `SECURITY.md` | security policy and threat model |
| `CONTRIBUTING.md` | contributor guide |
| `STRATEGY_INTERNAL.md` | internal strategy memo |
| `docs/README.md` | documentation index |
| `docs/ECOSYSTEM_REFERENCES.md` | external project inspiration and clean-room adoption rules |
| `docs/architecture/B7_EVERYDAY_OPERATOR.md` | mass adoption architecture |
| `docs/b7-first-run-foundation.md` | first-run setup foundation |
| `docs/b7-dictate-anywhere-foundation.md` | dictation foundation |
| `docs/b7-global-dictation-hotkey-prototype.md` | global dictation hotkey prototype |
| `docs/b7-dictation-insert-plan-approvals.md` | dictation insert plan approvals foundation |
| `docs/b7-local-document-chat-foundation.md` | local document chat foundation |
| `docs/b7-browser-research-source-capture.md` | browser research source capture foundation |
| `docs/b7-approval-center-foundation.md` | approval center foundation |
| `docs/b7-memory-control-center-foundation.md` | memory control center foundation |
| `docs/b7-friendly-diagcenter-messages.md` | friendly DiagCenter messages foundation |
| `docs/b10-platform-expansion.md` | B10 consumer platform expansion |
| `docs/architecture/B7_SKILLCOMPAT.md` | SkillCompat architecture |
| `docs/architecture/B8_INDUSTRIAL_PLUGIN.md` | IndustrialPlugin architecture |
| `docs/B7_EVERYDAY_OPERATOR_BACKLOG.md` | B7 implementation backlog |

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
| Dictation Insert Plan Approvals | in progress in bundled B7 PR |

## Risks

| Risk | Assessment | Mitigation |
|---|---|---|
| Product still feels too technical | low | First-run, dictation, document chat, research, approvals, memory and diagnostics pages now provide user-facing flows |
| Setup friction blocks adoption | high | One-click setup is still a priority; Friendly DiagCenter reduces troubleshooting friction |
| Old industrial positioning confuses new users | medium | Keep industrial features as B9 specialist plugin path |
| Voice and dictation reliability | medium | Push-to-talk baseline, browser recording, Whisper draft review and hotkey signal bridge are implemented; native OS hook still pending |
| User trust in automation | medium | Approval Center is connected to dictation insert plans; approved executor still pending |
| Memory feels creepy | medium | Memory Control Center exposes overview, manual add, delete and export foundation |
| Document answer quality | medium | Initial keyword retrieval works; vector search and page citations are future layers |
| Research result quality | medium | Current search is lightweight; full-page fetch and source scoring are future layers |
| Platform scope gets too large | high | Keep B10 behind B7/B8/B9 and implement in strict subtracks |
| Documentation drift | medium | Keep README, ROADMAP, PROJECT_STATUS and docs index synchronized |
| License risk from ecosystem inspiration | medium | Use clean-room implementation and explicit license review before code reuse |
| Protected standard text risk | high | No VDE/DIN/Beuth protected text in repository or fixtures |

## Next Best Step

After Dictation Insert Plan Approvals is merged, the next implementation step should be:

```text
feat: add native Windows tray hotkey runner
```

Expected scope:

- lightweight tray runner script or sidecar
- OS-level hotkey registration
- event bridge to `/dictation/hotkey-runner/signal`
- visible runner status
- no direct insert without approval
- tests and documentation

After that:

```text
feat: add approved clipboard insert executor
```

## Quality Gate for Future Work

Before any future PR or direct commit, check:

```text
1. Does this support B7 Everyday Operator or a clearly documented later block?
2. Does it preserve RiskLevels, ConfirmationFlow, AuditLog and WindowsAllowlist?
3. Does it make the product easier for normal Windows users?
4. Are docs updated if user-visible behavior changed?
5. Are tests or smoke checks defined for the new behavior?
```
