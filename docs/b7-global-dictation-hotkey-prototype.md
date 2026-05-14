# B7 Global Dictation Hotkey Prototype

This document describes the B7 Global Dictation Hotkey prototype.

## Goal

Dictate Anywhere needs a native Windows hotkey path. This first prototype adds a safe backend bridge before enabling real OS-level hooks.

The prototype provides:

- hotkey runner state
- configurable hotkey combo
- start and stop runner controls
- hotkey press signal endpoint
- connection to dictation session start
- UI controls in `/dictate.html`
- AuditLog events

## Important Safety Boundary

This layer does not register a real global Windows keyboard hook yet.

It also does not type into active applications.

The current mode is:

```text
prototype_signal_only
```

That means the backend can safely store hotkey intent and process a press signal. A later native tray runner can call the same endpoint once OS-level hotkey registration is implemented.

## Endpoints

```text
GET  /dictation/hotkey-runner/status
POST /dictation/hotkey-runner/start
POST /dictation/hotkey-runner/stop
POST /dictation/hotkey-runner/signal
```

Existing endpoint extended:

```text
POST /dictation/hotkey
GET  /dictation/status
```

`/dictation/status` now includes:

```text
hotkey_runner
```

## Runtime file

```text
data/dictation_hotkey_state.json
```

This is local runtime data and must not be committed.

## State model

```json
{
  "enabled": false,
  "registered": false,
  "runner_active": false,
  "combo": "Ctrl+Alt+Space",
  "mode": "prototype_signal_only",
  "last_event": null,
  "last_error": null,
  "safety": {
    "direct_insert_enabled": false,
    "approval_required_for_insert": true,
    "clipboard_review_only": true
  }
}
```

## Flow

1. User saves hotkey combo in `/dictate.html`.
2. User starts the hotkey runner prototype.
3. A press signal is sent to `/dictation/hotkey-runner/signal`.
4. JARVIS records `DictationHotkeyPressed`.
5. JARVIS starts a dictation session.
6. User records or uploads audio and receives a review draft.

## AuditLog events

| Event | Purpose |
|---|---|
| `DictationHotkeyConfigured` | hotkey combo or enabled state changed |
| `DictationHotkeyRunnerStarted` | prototype runner started |
| `DictationHotkeyRunnerStopped` | prototype runner stopped |
| `DictationHotkeyPressed` | prototype hotkey press signal received |

## Future native layer

Next implementation should add:

1. Windows tray runner
2. real OS-level global hotkey registration
3. safe event bridge to `/dictation/hotkey-runner/signal`
4. visible tray status
5. no direct app insertion without Approval Center approval
6. clipboard review fallback

## Manual smoke test

```powershell
jarvis-api
Start-Process http://127.0.0.1:8000/dictate.html
```

Then:

1. Save a hotkey combo
2. Start hotkey runner
3. Simulate hotkey press
4. Confirm dictation session becomes active
5. Stop hotkey runner
