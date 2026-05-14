# B7 Dictation Insert Plan Approvals

This document describes the B7 bridge between Dictate Anywhere insert plans and the Approval Center.

## Goal

Dictation insert plans describe a future action that may affect another application. That must not run silently.

This layer connects insert plans to Approval Center so the user can review the target app, method and dictated text preview before any future executor is allowed to act.

## Safety Boundary

This layer still does not type into other applications.

Direct insertion remains disabled:

```text
direct_insert_enabled: false
```

Approval requests are created for review only. A later approved executor must still check RiskLevel, ConfirmationFlow and WindowsAllowlist before doing anything.

## Endpoints

Existing endpoint:

```text
POST /dictation/drafts/{draft_id}/insert-plan
```

New endpoint:

```text
POST /dictation/insert-plans/{plan_id}/approval
```

Extended endpoint:

```text
GET /dictation/status
```

New status field:

```text
approval_linked_plan_count
```

## Insert Plan Fields

Insert plans now include:

```json
{
  "approval_required": true,
  "approval_id": null,
  "approval_status": null,
  "direct_insert_enabled": false
}
```

After approval request:

```json
{
  "status": "awaiting_approval",
  "approval_id": "...",
  "approval_status": "pending"
}
```

## Approval Payload

Approval Center receives:

```json
{
  "action_type": "dictation.insert_plan",
  "risk_level": "medium",
  "payload": {
    "plan_id": "...",
    "draft_id": "...",
    "target_app": "active_app",
    "method": "planned_direct_insert",
    "text_preview": "...",
    "full_text_length": 123,
    "direct_insert_enabled": false
  }
}
```

## UI

`/dictate.html` now includes:

- Create insert plan
- Request approval
- Status display for approval-linked plans

Review happens in:

```text
/approvals.html
```

## AuditLog Events

| Event | Purpose |
|---|---|
| `DictationInsertPlanCreated` | Insert plan was created |
| `ApprovalRequested` | Approval Center request was created |
| `DictationInsertPlanApprovalRequested` | Dictation plan was linked to an approval |

## Idempotency

Requesting approval twice for the same insert plan returns the existing approval instead of creating duplicates.

## Manual Smoke Test

```powershell
jarvis-api
Start-Process http://127.0.0.1:8000/dictate.html
```

Then:

1. Create or paste transcript
2. Create draft
3. Create insert plan
4. Request approval
5. Open `/approvals.html`
6. Confirm the pending request contains target app, method and text preview

## Future Layer

Next layer should add:

1. approved insert executor state machine
2. active app detection
3. clipboard review executor
4. direct insert executor only after explicit approval
5. deny reason feedback to Dictate Anywhere UI
