# JARVIS Project Status

This page gives a public snapshot of where JARVIS stands today: what already works, what is being hardened, and what comes next.

## Product direction

JARVIS is evolving into a local-first Windows AI operator for everyday PC work.

The current public promise is simple:

> Dictate, search your own documents, research with sources, and approve safe actions while keeping control local.

The roadmap keeps specialist depth, but the product now leads with ordinary daily usefulness first.

## Current status

| Area | Status | Notes |
|---|---:|---|
| Everyday operator foundation | complete | Dictation, local document Q&A, research, approvals, memory, and diagnostics exist |
| Desktop app wrapper | prototype complete | App-style launcher exists with browser fallback |
| Installer | candidate stage | One-click install flow exists; clean-machine polish and signing remain |
| Skill compatibility | in progress | Manifest and execution foundations exist; ecosystem hardening continues |
| Industrial plugin line | early stage | Specialist capability remains a planned extension, not the main product story |
| Platform expansion | foundation laid | APIs exist across several future tracks; product polish is the current priority |

## What already works

- first-run setup foundation
- dictation flow with reviewable drafts
- local document Q&A with source-linked answers
- browser research with captured sources
- Approval Center for reviewable actions
- visible memory controls
- plain-language diagnostics
- desktop launcher path

## What is being hardened now

| Workstream | Current focus |
|---|---|
| Packaging | Make installation and launch feel like a normal Windows app |
| Trust | Keep approvals, auditability, and local control visible |
| UX | Reduce setup friction and technical surface area |
| Release polish | Improve installer confidence, onboarding, and first impressions |

## Completed foundation

| Block | Status |
|---|---:|
| B1 Foundation | complete |
| B2 Agent System | complete |
| B3 WorkAgent + Knowledge | complete |
| B4 DiagCenter + Security | complete |
| B5 Dashboard + UI | complete |
| B6 Installer + QA | complete |
| B7 Everyday Operator | foundation complete |

## Next milestones

1. Finish release polish for the desktop experience.
2. Improve first-run onboarding and tray/app feel.
3. Harden skill compatibility without weakening the safety model.
4. Keep industrial workflows optional and clearly separated from the mass-user story.

## Main risks

| Risk | Current read |
|---|---|
| Setup still feels technical | improving, but not fully solved |
| Installer trust | still needs final polish and signing confidence |
| Product surface may look broader than it feels | keep demos and README anchored in real flows |
| Automation trust | continue making approvals and audit trails visible |

## Quality bar

Future work should keep answering five questions:

1. Does it make JARVIS more useful for a normal Windows user?
2. Does it preserve local-first behavior?
3. Does it keep risky actions visible and reviewable?
4. Does it reduce friction rather than add surface area?
5. Is the public documentation still honest after the change?

For versioned changes, see [`CHANGELOG.md`](CHANGELOG.md). For strategic sequencing, see [`ROADMAP.md`](ROADMAP.md).
