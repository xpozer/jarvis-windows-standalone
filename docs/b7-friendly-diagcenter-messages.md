# B7 Friendly DiagCenter Messages

This document describes the B7 Friendly DiagCenter layer.

## Goal

JARVIS diagnostics should be understandable for non-technical users.

The existing DiagCenter keeps all technical details. This B7 layer adds a friendly interpretation on top:

- plain-language status
- severity labels
- next steps
- repair hints
- RiskLevel per repair hint
- standalone `/diagnostics.html` page
- AuditLog event when viewed

## Page

```text
/diagnostics.html
```

Implementation:

```text
frontend/public/jarvis-diagnostics.html
```

## Endpoint

```text
GET /diagnostics/friendly
```

This endpoint wraps the existing technical DiagCenter result from:

```text
GET /diagnostic/center
```

## Severity model

Supported severities:

```text
ok
info
warning
action_needed
critical
```

## Output model

Example item:

```json
{
  "name": "Dependencies",
  "ok": false,
  "severity": "action_needed",
  "title": "Dependencies needs attention",
  "explanation": "JARVIS found something in Dependencies that probably needs setup or repair before the feature works reliably.",
  "next_steps": [
    "Run FIRST_SETUP again to install missing dependencies.",
    "Check whether Python and Node are available on this PC.",
    "Restart JARVIS after setup finishes."
  ],
  "repair_hint": {
    "available": true,
    "risk_level": "medium",
    "label": "Run setup repair",
    "description": "Re-run setup to restore missing Python, Node or package dependencies."
  }
}
```

## AuditLog events

| Event | Purpose |
|---|---|
| `FriendlyDiagCenterViewed` | user opened or requested friendly diagnostics |

## Safety notes

- this layer does not execute repairs
- repair hints are descriptions only
- later repair execution should go through Approval Center and RiskLevels
- technical diagnostics remain available through `/diagnose.html` and existing endpoints

## Future layers

Next diagnostic layers should add:

1. approved repair action creation in Approval Center
2. one-click safe repair requests
3. persistent diagnostic history
4. log excerpt viewer with personal-data masking
5. first-run setup repair integration
6. clear installer health cards

## Manual smoke test

```powershell
jarvis-api
Start-Process http://127.0.0.1:8000/diagnostics.html
```

Then:

1. Run friendly diagnostics
2. Confirm severity counts are visible
3. Confirm next steps are visible
4. Confirm repair hints show RiskLevel
5. Open technical diagnostics from the page
