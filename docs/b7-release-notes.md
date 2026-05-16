# B7 Foundation Release Notes

> Historical milestone: B7 established the first broad user-facing layer. The current roadmap phase is B12 All-Day Assistant hardening and polish.

## Release Scope

B7 marked the Everyday Operator foundation as complete.

This release did not mean JARVIS was already a fully polished consumer app. It meant the first broad user-facing foundation existed and was documented.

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

## Why B7 mattered

B7 was the point where JARVIS became understandable as a product rather than only as a technical system.

It established the mass-user foundation later expanded by B8, B10, B11, and the current B12 hardening phase.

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

- Direct app insertion remained disabled.
- The approved clipboard executor only returned approved text for clipboard review.
- The user still pasted manually into the target application.
- Microphone remained default off.
- Hotkey runner was a safe signal bridge and skeleton, not a full low-level keyboard hook.
- Memory was visible, deletable and exportable.
- Approval Center remained the review gate for medium-risk actions.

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

## What came next

After B7, JARVIS moved into:

1. B8 SkillCompat
2. B10 Platform Expansion
3. B11 Daily Life Layer
4. B12 All-Day Assistant hardening and polish
