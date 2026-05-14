# B7 Foundation Smoke Test

This smoke test verifies the B7 Everyday Operator foundation after a fresh pull or release candidate.

## Preconditions

- Windows 10 or Windows 11
- Python environment installed through project setup
- Backend can start with `jarvis-api`
- Browser can open `http://127.0.0.1:8000`
- Whisper dependencies are optional for the full audio transcription step

## Start Backend

```powershell
jarvis-api
```

Verify:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Expected:

```text
Backend responds without connection error.
```

## 1. First Run

Open:

```text
http://127.0.0.1:8000/first-run.html
```

Check:

- page loads
- provider readiness is visible
- microphone readiness is visible
- workspace readiness is visible

Pass condition:

```text
User can understand what setup state JARVIS is in.
```

## 2. Dictation Draft Flow

Open:

```text
http://127.0.0.1:8000/dictate.html
```

Steps:

1. Type a short transcript manually into the transcript field.
2. Click `Create draft`.
3. Click `Create insert plan`.
4. Click `Request approval`.

Pass condition:

```text
A draft exists, an insert plan exists and an approval request is created.
```

## 3. Approval Flow

Open:

```text
http://127.0.0.1:8000/approvals.html
```

Steps:

1. Refresh pending approvals.
2. Locate the dictation insert plan request.
3. Confirm RiskLevel is visible.
4. Approve the request.

Pass condition:

```text
Approval changes from pending to approved.
```

## 4. Approved Clipboard Executor

Return to:

```text
http://127.0.0.1:8000/dictate.html
```

Steps:

1. Click `Execute approved clipboard`.
2. Confirm the page says approved text was copied or is ready for clipboard review.
3. Paste manually into Notepad or another safe local text field.

Pass condition:

```text
Text is available for manual paste. JARVIS does not type directly into the app.
```

## 5. Hotkey Runner Skeleton

From project root:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/JARVIS_HOTKEY_RUNNER.ps1
```

Steps:

1. Press Enter once in the runner.
2. Open `/dictate.html`.
3. Refresh status.

Pass condition:

```text
Hotkey runner signal is visible and dictation session can become active.
```

## 6. Local Documents

Open:

```text
http://127.0.0.1:8000/documents.html
```

Steps:

1. Upload a small text document.
2. Ask a basic question about it.
3. Check that the answer includes source references or source-linked context.

Pass condition:

```text
Document is indexed and answer references uploaded content.
```

## 7. Browser Research

Open:

```text
http://127.0.0.1:8000/research.html
```

Steps:

1. Ask a simple research question.
2. Confirm sources appear.
3. Refresh history.

Pass condition:

```text
Research answer and captured sources are visible and saved in local history.
```

## 8. Memory Control

Open:

```text
http://127.0.0.1:8000/memory.html
```

Steps:

1. Add a manual memory fact.
2. Refresh.
3. Export memory.
4. Delete the created fact.

Pass condition:

```text
Memory is visible, exportable and deletable.
```

## 9. Friendly Diagnostics

Open:

```text
http://127.0.0.1:8000/diagnostics.html
```

Steps:

1. Run friendly diagnostics.
2. Confirm severity counts are visible.
3. Confirm next steps are visible.
4. Open technical diagnostics.

Pass condition:

```text
A non-technical user can understand the current system state and next step.
```

## Final Pass Criteria

B7 foundation smoke test passes when:

- all user-facing B7 pages load
- dictation draft to approval to clipboard review works
- local document chat works with a small file
- browser research captures sources
- Approval Center handles approve/deny
- Memory Control Center can add, export and delete
- Friendly Diagnostics explain system state
- no direct app typing occurs without explicit future executor path
