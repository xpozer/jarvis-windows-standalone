# B8 SkillCompat Manifest Registry

This document describes the first B8 SkillCompat manifest registry slice.

## Scope

The registry accepts agentskills.io-compatible manifests as local data and stores validated installed skill metadata. It does not execute skill code yet.

Delivered in this slice:

- Pydantic manifest models
- schema version validation
- permission-to-RiskLevel mapping
- local registry storage
- read-only installed skill API
- inline manifest install API for local and test use
- `SkillInstalled` AuditLog event
- DiagCenter health check for malformed installed manifests

## API

```text
GET  /skills/compat/status
GET  /skills/compat/schema
GET  /skills/compat/installed
POST /skills/compat/install
GET  /diagnostic/center
```

`POST /skills/compat/install` accepts:

```json
{
  "manifest": {
    "schema_version": "1.0",
    "name": "local-note-helper",
    "version": "0.1.0",
    "description": "Creates local note drafts from user supplied text.",
    "author": { "name": "Example Author" },
    "license": "MIT",
    "permissions": [
      {
        "name": "filesystem",
        "scope": "workspace",
        "access": "read",
        "required": true,
        "reason": "Read local notes selected by the user."
      }
    ],
    "inputs": [{ "name": "text", "type": "string", "required": true, "description": "Draft text" }],
    "outputs": [{ "name": "draft", "type": "string", "description": "Generated draft" }],
    "examples": [{ "title": "Draft note", "input": { "text": "hello" }, "output": { "draft": "hello" } }],
    "tags": ["notes", "local"],
    "runtime": { "type": "python", "entrypoint": "handler.py" }
  },
  "source": {
    "catalog": "local",
    "url": "file://local-note-helper",
    "checksum": "sha256:test"
  }
}
```

## Risk Mapping

| Permission | Access / scope | RiskLevel |
|---|---|---:|
| `filesystem` | `read` within workspace | low |
| `filesystem` | `write`, `append`, `modify` | medium |
| `filesystem` | `execute`, `delete`, `shell` | high |
| `network` / `http` | any internet or external scope | high |

The installed skill risk is the highest permission risk or the manifest-declared `risk_level`, whichever is higher.

## DiagCenter Health

The technical DiagCenter includes `SkillCompat Manifests`. The check reloads installed registry entries and validates each stored manifest without executing skill code. Invalid registry JSON, non-list registry data, missing manifest objects and schema-invalid manifests report `ok: false` with stable issue codes such as `invalid_registry`, `missing_manifest` and `invalid_manifest`.

## Current Boundaries

This slice intentionally does not run skills, download remote sources, grant network access, or bypass ConfirmationFlow. Execution, sandboxing, revocation and rollback belong to the next B8 milestones.
