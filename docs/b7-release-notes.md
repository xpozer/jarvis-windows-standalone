# B7 Foundation Release Notes

## Release Scope

B7 marks the Everyday Operator foundation as complete.

This release does not mean JARVIS is a fully polished consumer installer yet. It means the core user-facing foundation exists and is documented.

## Added

- First-run setup foundation
- Provider readiness foundation
- Microphone safety readiness
- Workspace readiness foundation
- Dictation state
- Browser audio recording
- Whisper audio upload and draft creation when Whisper dependencies are installed
- Dictation draft model
- Insert plan model
- Hotkey runner prototype
- Windows hotkey runner skeleton
- Dictation insert plan approval bridge
- Approved clipboard executor
- Local document ingestion foundation
- Source-linked local document chat
- Browser research source capture
- Local research history
- Approval Center
- Memory Control Center
- Friendly DiagCenter messages
- B7 completion documentation
- B7 smoke test
- B7 release checklist

## User-Facing Pages

| Page | Purpose |
|---|---|
| `/first-run.html` | first-run setup foundation |
| `/dictate.html` | dictation, drafts, insert plans, approval request, approved clipboard executor |
| `/documents.html` | local document upload and source-linked Q&A |
| `/research.html` | browser research with captured sources and local history |
| `/approvals.html` | pending action review with RiskLevel and approve/deny flow |
| `/memory.html` | visible memory, manual facts, deletion and export |
| `/diagnostics.html` | friendly diagnostics with next steps and repair hints |
| `/diagnose.html` | technical diagnostics |

## Safety Boundaries

- Direct app insertion remains disabled.
- The approved clipboard executor only returns approved text for clipboard review.
- The user still pastes manually into the target application.
- Microphone remains default off.
- Hotkey runner is a safe signal bridge and skeleton, not a full low-level keyboard hook.
- Memory is visible, deletable and exportable.
- Approval Center remains the review gate for medium-risk actions.

## Recommended Smoke Test

Use:

```text
docs/b7-smoke-test.md
```

## Release Hardening Checklist

Use:

```text
docs/b7-release-checklist.md
```

## Next Strategic Phase

Recommended next implementation phase:

```text
B8 SkillCompat
```

Recommended alternative before B8:

```text
Signed one-click Windows installer candidate
```
