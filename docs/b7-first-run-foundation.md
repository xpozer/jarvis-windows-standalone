# B7 First Run Foundation

This document describes the first technical foundation for the B7 Everyday Operator onboarding flow.

## Goal

A normal Windows user should be able to start JARVIS and complete setup without understanding developer tooling.

The first foundation is intentionally small:

- persistent first-run state
- setup status endpoint
- setup completion endpoint
- setup reset endpoint
- privacy-safe defaults
- AuditLog event when setup completes

## Endpoints

```text
GET  /first-run/status
POST /first-run/complete
POST /first-run/reset
```

## State file

The backend stores local setup state in:

```text
data/first_run.json
```

This file is runtime data and must not be committed.

## Default state

```json
{
  "completed": false,
  "mode": "local",
  "provider": "ollama",
  "model": null,
  "workspace_path": null,
  "steps": {
    "provider_choice": false,
    "microphone_test": false,
    "workspace_folder": false,
    "privacy_summary": false
  },
  "privacy": {
    "telemetry": false,
    "mic_default_off": true,
    "local_first": true,
    "requires_approval_for_side_effects": true
  }
}
```

## Completion payload

```json
{
  "mode": "local",
  "provider": "ollama",
  "model": "qwen3:8b",
  "workspace_path": "C:/Users/Example/Documents/JARVIS",
  "steps": {
    "provider_choice": true,
    "microphone_test": true,
    "workspace_folder": true,
    "privacy_summary": true
  }
}
```

Supported modes:

```text
local
cloud
hybrid
```

Invalid modes fall back to `local`.

## AuditLog

Completing setup emits:

```text
FirstRunCompleted
```

Resetting setup emits:

```text
FirstRunReset
```

## Safety defaults

B7 onboarding must preserve:

- telemetry off by default
- microphone off by default
- local-first default
- approval required for side-effect actions

## Next frontend step

The next PR should add the first visible wizard shell:

1. Welcome screen
2. Provider mode selection
3. Microphone test placeholder
4. Workspace folder placeholder
5. Privacy summary
6. Complete setup button calling `/first-run/complete`
