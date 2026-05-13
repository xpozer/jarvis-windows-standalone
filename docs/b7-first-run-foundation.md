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
- standalone first-run wizard shell

## Wizard page

The first visible B7 onboarding shell is available at:

```text
/first-run.html
```

Implementation file:

```text
frontend/public/jarvis-first-run.html
```

This page intentionally avoids touching the large existing React app shell. It gives JARVIS a stable onboarding entrypoint that can later be replaced or embedded into the React UI.

The page can:

- load `/first-run/status`
- complete setup through `/first-run/complete`
- reset setup through `/first-run/reset`
- show local-first privacy defaults
- store provider mode, provider, model and workspace path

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

The standalone shell should later become a full React wizard with:

1. Welcome screen
2. Provider health check
3. Real microphone test
4. Native workspace folder picker
5. Privacy summary
6. Completion screen
7. Link into Everyday Operator dashboard
