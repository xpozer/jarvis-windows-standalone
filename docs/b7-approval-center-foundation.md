# B7 Approval Center Foundation

This document describes the B7 Approval Center foundation.

## Goal

JARVIS needs a clear place where users can review risky actions before execution.

The Approval Center provides:

- pending action model
- RiskLevel display
- approve and deny endpoints
- local approval history
- standalone `/approvals.html` page
- AuditLog events

## Page

```text
/approvals.html
```

Implementation:

```text
frontend/public/jarvis-approvals.html
```

## Endpoints

```text
GET    /approvals/status
GET    /approvals
POST   /approvals
GET    /approvals/{approval_id}
POST   /approvals/{approval_id}/approve
POST   /approvals/{approval_id}/deny
DELETE /approvals/decided
POST   /approvals/demo
```

## Runtime file

```text
data/approval_center.json
```

This is local runtime data and must not be committed.

## Approval model

```json
{
  "id": "...",
  "title": "Copy dictation draft to active app",
  "description": "Review first action before direct execution.",
  "risk_level": "medium",
  "action_type": "dictation.insert_plan",
  "payload": {
    "target_app": "active_app"
  },
  "source": "dictation",
  "status": "pending",
  "decision_reason": null,
  "created_at": "...",
  "updated_at": "...",
  "decided_at": null
}
```

## Risk levels

Supported values:

```text
low
medium
high
```

Invalid risk levels fall back to `medium`.

## Status values

Supported values:

```text
pending
approved
denied
expired
```

## AuditLog events

| Event | Purpose |
|---|---|
| `ApprovalRequested` | action was submitted for review |
| `ApprovalAccepted` | user approved an action |
| `ApprovalDenied` | user denied an action |
| `ApprovalHistoryCleared` | decided approval history was cleared |

## Current behavior

This foundation records approvals and decisions. It does not execute actions after approval yet.

That separation is intentional. Future action runners should consume approved items and execute them only through the correct RiskLevel and ConfirmationFlow path.

## Future layers

Next layers should add:

1. integration with Dictation Insert Plans
2. integration with SkillCompat runtime
3. integration with DiagCenter repair suggestions
4. approved action executor
5. expiry handling
6. richer payload diff view
7. notification badge in the main UI

## Manual smoke test

```powershell
jarvis-api
Start-Process http://127.0.0.1:8000/approvals.html
```

Then:

1. Seed demo approvals
2. Approve one item
3. Deny one item
4. Create a manual request
5. Clear decided items
6. Confirm pending items remain
