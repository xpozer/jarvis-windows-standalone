# B8 SkillCompat — Ecosystem Compatibility Notes

JARVIS B8 uses an agentskills.io-compatible manifest format. This document describes
interoperability with Hermes Agent, OpenClaw and the agentskills.io skill catalog.

---

## Manifest Format

JARVIS reads skill manifests in YAML or JSON. The minimum required fields are:

```yaml
name: my-skill
version: "1.0.0"
description: What this skill does
license: MIT
permissions:
  - filesystem:read
inputs:
  query:
    type: string
    description: Input query
outputs:
  result:
    type: string
    description: Result text
examples:
  - input: { query: "hello" }
    output: { result: "Hello, World!" }
tags: [utility]
```

Optional JARVIS-specific fields:

```yaml
risk_level: low         # low | medium | high (inferred from permissions if omitted)
entrypoint: main.py     # relative path to executable entrypoint
runtime: python         # python (only supported runtime)
x_jarvis_trust: sandboxed  # trusted | sandboxed | blocked (default: sandboxed)
```

---

## Hermes Agent Compatibility

Hermes Agent skills use a compatible manifest format. JARVIS can install Hermes skills
directly if they:

1. Include a `skill.yml` at the archive root.
2. Declare `runtime: python` (other runtimes are not yet supported).
3. Use only `filesystem:read`, `filesystem:write`, `network:http_get`, `network:http_post`,
   or `system:process` permissions.

**Known differences:**
- Hermes uses `capabilities` instead of `permissions` in some versions. JARVIS maps
  `capabilities` entries to permissions automatically.
- Hermes `timeout_ms` maps to JARVIS `execution.timeout_seconds` (divide by 1000).
- Hermes `output_limit_bytes` maps to JARVIS `execution.max_output_bytes`.

---

## OpenClaw Compatibility

OpenClaw skills are structurally similar to agentskills.io manifests.

**Supported:**
- OpenClaw skill ZIP archives installable via `POST /skills/compat/install-from-url`
- OpenClaw `skill.json` manifest format (JARVIS parses JSON and YAML)
- OpenClaw permission names map directly to JARVIS permission-to-RiskLevel mapper

**Not supported:**
- OpenClaw cloud execution (JARVIS runs skills locally only)
- OpenClaw OAuth flows within skill execution (no browser context)
- OpenClaw skill marketplace auto-sync (manual install via URL required)

---

## Permission to RiskLevel Mapping

| Permission | JARVIS RiskLevel |
|---|---|
| `filesystem:read` | low |
| `filesystem:write` | medium |
| `network:http_get` | low |
| `network:http_post` | medium |
| `system:process` | high |
| `shell` | high |
| `clipboard:read` | low |
| `clipboard:write` | medium |
| `audio:record` | high |

---

## Installing Community Skills

Via URL (JARVIS UI or API):

```http
POST /skills/compat/install-from-url
Content-Type: application/json

{
  "url": "https://github.com/example/my-skill/releases/download/v1.0/skill.zip",
  "checksum": "abc123...",
  "catalog": "github"
}
```

Via local manifest:

```http
POST /skills/compat/install
Content-Type: application/json

{
  "manifest": { "name": "my-skill", "version": "1.0.0", ... }
}
```

---

## CI Validation

Community skills under `src/skills/community/` are automatically validated on every PR
via `.github/workflows/skill-validation.yml`. The workflow checks:

- Required manifest fields are present
- `risk_level` is valid (`low`, `medium`, `high`)
- Shell permissions require `risk_level: high`
- `network:http_post` requires `risk_level: high` or above
