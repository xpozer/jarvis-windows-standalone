# B7 Memory Control Center Foundation

This document describes the B7 Memory Control Center foundation.

## Goal

JARVIS memory must be visible, explainable and user-controlled.

The Memory Control Center provides:

- memory overview endpoint
- manual fact creation
- fact deletion
- session deletion
- export endpoint
- standalone `/memory.html` page
- AuditLog events for memory changes

## Page

```text
/memory.html
```

Implementation:

```text
frontend/public/jarvis-memory.html
```

## Endpoints

New or extended endpoints:

```text
GET    /memory/control
POST   /memory/facts
GET    /memory/facts
DELETE /memory/facts/{fact_id}
GET    /memory/export
DELETE /memory/session/{session_id}
DELETE /memory/message/{message_id}
POST   /memory/forget/preview
POST   /memory/forget/confirm
```

Existing memory endpoints remain available.

## Runtime data

Memory facts and conversation sessions are stored in the existing runtime memory database.

The Memory Control Center does not introduce a second memory store.

## Control model

The current foundation exposes these controls:

```json
{
  "can_export": true,
  "can_delete_facts": true,
  "can_delete_messages": true,
  "can_forget_by_query": true,
  "memory_enabled": true
}
```

## AuditLog events

| Event | Purpose |
|---|---|
| `memory.control.fact.created` | user created a memory fact manually |
| `memory.control.fact.deleted` | user deleted a fact from Memory Control Center |
| `memory.control.session.deleted` | user deleted a memory session |
| `memory.control.message.deleted` | user deleted a stored message |
| `memory.control.exported` | user exported memory data |
| `memory.forget.confirmed` | user confirmed forget operation |

## Safety notes

- memory deletion is medium risk
- export is low risk but user visible
- automatic memory disable is not implemented yet
- the current `enabled` flag is informational because existing fact rows do not yet support disabled state

## Future layers

Next memory layers should add:

1. enable and disable state per memory item
2. global memory off switch
3. memory retention settings
4. import from export
5. richer source viewer
6. approval flow for bulk forget
7. search and filter UI
8. memory confidence editor

## Manual smoke test

```powershell
jarvis-api
Start-Process http://127.0.0.1:8000/memory.html
```

Then:

1. Add a manual memory fact
2. Refresh memory overview
3. Export memory
4. Delete the created fact
5. Confirm the fact no longer appears
