# JARVIS Documentation

This directory contains the project documentation for JARVIS Windows Standalone.

The root `README.md` explains the product direction. This index helps contributors find the deeper documentation.

## Product direction

| Document | Purpose |
|---|---|
| [`../README.md`](../README.md) | project front page and Everyday Operator positioning |
| [`../ROADMAP.md`](../ROADMAP.md) | B1 to B10 roadmap with B7 foundation complete |
| [`../PROJECT_STATUS.md`](../PROJECT_STATUS.md) | current project status and open risks |
| [`../CHANGELOG.md`](../CHANGELOG.md) | versioned changes |
| [`b7-release-notes.md`](b7-release-notes.md) | B7 foundation release notes |
| [`b7-smoke-test.md`](b7-smoke-test.md) | B7 foundation smoke test |
| [`b7-release-checklist.md`](b7-release-checklist.md) | B7 release hardening checklist |
| [`desktop-app-wrapper.md`](desktop-app-wrapper.md) | desktop wrapper prototype for JARVIS as a Windows app |
| [`windows-installer-candidate.md`](windows-installer-candidate.md) | one-click Windows installer candidate and signing preparation |
| [`../LAUNCH.md`](../LAUNCH.md) | 90-day launch plan |
| [`../COMPARISON.md`](../COMPARISON.md) | comparison against other projects |
| [`../STRATEGY_INTERNAL.md`](../STRATEGY_INTERNAL.md) | internal strategy memo and positioning notes |

## Architecture

| Document | Purpose |
|---|---|
| [`architecture/B7_EVERYDAY_OPERATOR.md`](architecture/B7_EVERYDAY_OPERATOR.md) | mass adoption architecture for everyday Windows users |
| [`b7-completion.md`](b7-completion.md) | B7 Everyday Operator foundation completion summary and smoke test |
| [`b7-first-run-foundation.md`](b7-first-run-foundation.md) | B7 first-run setup state, endpoints and audit events |
| [`b7-dictate-anywhere-foundation.md`](b7-dictate-anywhere-foundation.md) | B7 dictation state, draft and review-first insert foundation |
| [`b7-global-dictation-hotkey-prototype.md`](b7-global-dictation-hotkey-prototype.md) | B7 global dictation hotkey prototype with safe signal bridge |
| [`b7-dictation-insert-plan-approvals.md`](b7-dictation-insert-plan-approvals.md) | B7 dictation insert plans linked to Approval Center review |
| [`b7-local-document-chat-foundation.md`](b7-local-document-chat-foundation.md) | B7 local document upload, chunking and source-linked Q&A foundation |
| [`b7-browser-research-source-capture.md`](b7-browser-research-source-capture.md) | B7 browser research with captured sources and local history |
| [`b7-approval-center-foundation.md`](b7-approval-center-foundation.md) | B7 pending action review, RiskLevel display and approval decisions |
| [`b7-memory-control-center-foundation.md`](b7-memory-control-center-foundation.md) | B7 visible memory, fact creation, deletion and export controls |
| [`b7-friendly-diagcenter-messages.md`](b7-friendly-diagcenter-messages.md) | B7 plain-language DiagCenter summaries, next steps and repair hints |
| [`b8-skillcompat-manifest-registry.md`](b8-skillcompat-manifest-registry.md) | B8 SkillCompat manifest registry foundation |
| [`b10-platform-expansion.md`](b10-platform-expansion.md) | B10 consumer platform expansion after B7/B8/B9 |
| [`architecture/B7_SKILLCOMPAT.md`](architecture/B7_SKILLCOMPAT.md) | agentskills.io-compatible skill runtime architecture, now strategically B8 |
| [`architecture/B8_INDUSTRIAL_PLUGIN.md`](architecture/B8_INDUSTRIAL_PLUGIN.md) | industrial plugin architecture, now strategically B9 |

## Ecosystem and strategy

| Document | Purpose |
|---|---|
| [`ECOSYSTEM_REFERENCES.md`](ECOSYSTEM_REFERENCES.md) | OpenJarvis, isair/jarvis, Open Interpreter and AnythingLLM references with clean-room adoption rules |
| [`B7_EVERYDAY_OPERATOR_BACKLOG.md`](B7_EVERYDAY_OPERATOR_BACKLOG.md) | prioritized B7 implementation backlog |
| [`AI_IMPROVEMENT_PROMPT.md`](AI_IMPROVEMENT_PROMPT.md) | working prompt for AI-assisted project improvements |
| [`REPO_POLISH_REVIEW.md`](REPO_POLISH_REVIEW.md) | repository polish and first-impression review |

## Operations

| Document | Purpose |
|---|---|
| [`installer-readiness.md`](installer-readiness.md) | installer readiness checks |
| [`backend-health-check.md`](backend-health-check.md) | backend health check behavior |
| [`diagcenter.md`](diagcenter.md) | DiagCenter overview |
| [`release-zip-workflow.md`](release-zip-workflow.md) | release ZIP workflow |
| [`credential-permission-vault.md`](credential-permission-vault.md) | credential and permission vault design |

## Main folders

| Folder | Purpose |
|---|---|
| [`../backend/`](../backend/) | FastAPI runtime, routes and services |
| [`../frontend/`](../frontend/) | React and TypeScript UI |
| [`../scripts/`](../scripts/) | installer, maintenance and development scripts |
| [`../config/`](../config/) | safe configuration examples and non-secret defaults |
| [`../tests/`](../tests/) | automated tests and safety checks |

Each main folder now has its own README entrypoint.

## Documentation rules

- Keep the root README focused on product value and first impression.
- Put detailed architecture and roadmap material in `docs/`.
- Do not commit private customer data, real credentials, protected norm text or local runtime files.
- Link new relevant documents from this index.
