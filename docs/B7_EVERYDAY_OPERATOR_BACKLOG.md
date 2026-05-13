# B7 Everyday Operator Backlog

This backlog turns the mass-adoption roadmap into concrete implementation issues.

The goal is to learn from proven product patterns in OpenJarvis, isair/jarvis, Open Interpreter and AnythingLLM, then rebuild the useful parts inside the JARVIS architecture with proper attribution and license discipline.

Reference: `docs/ECOSYSTEM_REFERENCES.md`

## Priority 0: Product Promise

### 1. Build first-run wizard for non-developers

Labels: `block:B7`, `type:feat`, `priority:high`, `area:onboarding`

Acceptance criteria:

- User can choose local, cloud or hybrid model path.
- Microphone test is included.
- Workspace folder selection is included.
- Privacy summary is shown.
- Setup completion writes `FirstRunCompleted` to AuditLog.

### 2. Reposition homepage and app copy around Everyday Operator

Labels: `block:B7`, `type:docs`, `priority:high`, `area:product`

Acceptance criteria:

- README leads with everyday value.
- Dashboard leads with Dictation, Documents, Research, Drafts, Approvals and Memory.
- Industrial features are documented as specialist plugins.

## Priority 1: Dictate Anywhere

### 3. Implement global push-to-talk hotkey

Labels: `block:B7`, `type:feat`, `priority:high`, `area:voice`

Acceptance criteria:

- User can configure a global hotkey.
- Recording state is visible.
- Mic remains off until hotkey is pressed.
- Hotkey can be disabled.

### 4. Insert dictated text into active Windows app

Labels: `block:B7`, `type:feat`, `priority:high`, `area:dictation`

Acceptance criteria:

- Dictated text can be inserted into common text fields.
- Clipboard fallback exists.
- User can preview before insertion if configured.
- Insertion writes `DictationInserted` to AuditLog.

### 5. Add dictation correction panel

Labels: `block:B7`, `type:feat`, `priority:medium`, `area:voice`

Acceptance criteria:

- Transcript preview is editable.
- User can copy, insert or discard.
- Correction history is not stored unless user opts in.

## Priority 2: Local Documents

### 6. Add local document drop zone

Labels: `block:B7`, `type:feat`, `priority:high`, `area:documents`

Acceptance criteria:

- User can drop files or select folder.
- WindowsAllowlist validates scope.
- Indexing progress is visible.
- Unsupported files show clear messages.

### 7. Implement source-linked document chat

Labels: `block:B7`, `type:feat`, `priority:high`, `area:documents`

Acceptance criteria:

- Answers include source file names.
- PDF answers include page reference when available.
- XLSX answers include sheet reference when available.
- User can open source location.

### 8. Add document removal and forget controls

Labels: `block:B7`, `type:feat`, `priority:high`, `area:privacy`

Acceptance criteria:

- User can remove a document from index.
- User can remove a full folder or workspace.
- Deletion writes `DocumentRemoved` to AuditLog.

## Priority 3: Research with Sources

### 9. Build source-first browser research workflow

Labels: `block:B7`, `type:feat`, `priority:high`, `area:research`

Acceptance criteria:

- User enters research question.
- JARVIS returns cited summary.
- Each source is listed with title and URL.
- Output includes confidence notes or unknowns.

### 10. Add research draft writer

Labels: `block:B7`, `type:feat`, `priority:medium`, `area:drafts`

Acceptance criteria:

- User can generate summary, email, note or checklist from research.
- Draft is clearly marked as draft.
- No automatic sending.

## Priority 4: Safe Actions and Memory

### 11. Build Approval Center

Labels: `block:B7`, `type:feat`, `priority:high`, `area:security`

Acceptance criteria:

- Pending actions are listed in one view.
- Each action shows target, risk, summary and exact payload.
- User can approve or deny.
- Decision writes AuditLog event.

### 12. Add Read / Draft / Execute UI language

Labels: `block:B7`, `type:feat`, `priority:high`, `area:ux`

Acceptance criteria:

- Low risk appears as Read.
- Medium risk appears as Draft.
- High risk appears as Execute.
- Technical RiskLevel remains visible in advanced details.

### 13. Build memory control center

Labels: `block:B7`, `type:feat`, `priority:high`, `area:memory`

Acceptance criteria:

- User can view saved memories.
- User can edit saved memory.
- User can delete saved memory.
- User can forget by topic.
- User can approve suggested memories.

## Priority 5: Friendly Diagnostics

### 14. Translate DiagCenter output into normal user language

Labels: `block:B7`, `type:feat`, `priority:high`, `area:diagnostics`

Acceptance criteria:

- Common failures get plain-language explanation.
- Each failure has one next action.
- Advanced details remain available.

### 15. Add everyday release smoke test

Labels: `block:B7`, `type:test`, `priority:high`, `area:qa`

Acceptance criteria:

- Smoke test covers first-run setup.
- Dictation flow is checked.
- Document ingestion flow is checked.
- Approval flow is checked.
- Memory delete flow is checked.
