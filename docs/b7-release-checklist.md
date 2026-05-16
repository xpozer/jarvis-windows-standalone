# B7 Release Hardening Checklist

> Historical checklist: this document belongs to the B7 milestone. The current roadmap phase is B12 All-Day Assistant hardening and polish.

This checklist prepared the B7 Everyday Operator foundation for a public release candidate.

## Release Goal

Ship a Windows-first local AI assistant foundation that could be understood and tested by non-technical users.

## Required Before Public Release

### Repository

- [ ] README clearly states B7 Foundation Complete.
- [ ] README links all B7 user-facing pages.
- [ ] ROADMAP marks B7 as foundation complete.
- [ ] PROJECT_STATUS marks B7 as foundation complete.
- [ ] CHANGELOG or release notes include B7 scope.
- [ ] Documentation index links B7 completion, smoke test and release checklist.
- [ ] No private data, secrets, customer names or protected norm text are committed.

### Setup and Installer

- [ ] `INSTALL_JARVIS.bat` starts without policy failure on a clean Windows test machine.
- [ ] `START_JARVIS.bat` starts backend and frontend path expected by the release.
- [ ] `DIAGNOSE.bat` produces a useful result.
- [ ] `REPAIR.bat` does not delete user data without explicit confirmation.
- [ ] Release ZIP excludes runtime data, secrets, caches and virtual environments.
- [ ] Release ZIP includes visible root entrypoints only.

### Backend

- [ ] `/health` responds.
- [ ] `/first-run/status` responds.
- [ ] `/dictation/status` responds.
- [ ] `/document-chat/status` responds.
- [ ] `/research/status` responds.
- [ ] `/approvals/status` responds.
- [ ] `/memory/control` responds.
- [ ] `/diagnostics/friendly` responds.

### B7 Pages

- [ ] `/first-run.html` loads.
- [ ] `/dictate.html` loads.
- [ ] `/documents.html` loads.
- [ ] `/research.html` loads.
- [ ] `/approvals.html` loads.
- [ ] `/memory.html` loads.
- [ ] `/diagnostics.html` loads.
- [ ] `/diagnose.html` still loads for technical diagnostics.

### Dictation Safety

- [ ] Microphone is default off.
- [ ] Browser recording requires user action.
- [ ] Whisper missing dependency shows a useful error instead of crashing.
- [ ] Draft creation works without Whisper by manual text input.
- [ ] Insert plan creation works.
- [ ] Insert plan approval request works.
- [ ] Approval request appears in Approval Center.
- [ ] Approved clipboard executor requires approved status.
- [ ] Direct app typing remains disabled.

### Local Documents

- [ ] Small TXT upload works.
- [ ] Small PDF upload works if dependency path is available.
- [ ] Question answering returns source-linked context.
- [ ] Large or unsupported file produces a useful error.

### Browser Research

- [ ] Research query returns captured sources.
- [ ] Source IDs are visible.
- [ ] Local research history stores the result.
- [ ] History can be cleared if supported.

### Approval Center

- [ ] Manual approval request can be created.
- [ ] Pending approvals are visible.
- [ ] Approve works.
- [ ] Deny works.
- [ ] Decided history can be cleared without removing pending approvals.

### Memory

- [ ] Manual memory fact can be added.
- [ ] Memory facts are visible.
- [ ] Memory export works.
- [ ] Memory fact deletion works.
- [ ] Session deletion still requires explicit action.

### Diagnostics

- [ ] Friendly diagnostics show headline status.
- [ ] Severity counts are visible.
- [ ] Next steps are visible.
- [ ] Repair hints include RiskLevel.
- [ ] Technical diagnostics remain available.

### Tests

Run at least:

```powershell
pytest tests/backend/test_b7_completion_bundle.py -q
pytest tests/backend/test_b7_dictation_insert_plan_approvals.py -q
pytest tests/backend/test_b7_dictation_hotkey.py -q
pytest tests/backend/test_b7_friendly_diagcenter.py -q
pytest tests/backend/test_b7_memory_control_center.py -q
pytest tests/backend/test_b7_approval_center.py -q
pytest tests/backend/test_b7_research_capture.py -q
pytest tests/backend/test_b7_local_document_chat.py -q
```

## Historical note

This checklist is preserved because B7 was a major public foundation milestone. New public release work should use current-phase release criteria instead of treating this file as the active release gate.
