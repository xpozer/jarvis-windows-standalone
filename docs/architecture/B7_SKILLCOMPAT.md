# B7 SkillCompat Architecture

B7 adds an agentskills.io-compatible skill layer to JARVIS. It preserves the existing JARVIS safety model: AgentRegistry, ToolRegistry with RiskLevels, ConfirmationFlow, AuditLog, DiagCenter 2.0 and WindowsAllowlist.

Assumption: agentskills.io-compatible manifests are YAML or JSON documents with metadata, permissions, inputs, outputs, examples and runtime metadata. JARVIS validates against a pinned local schema.

## Module Diagram

```mermaid
flowchart TB
    Catalog[External Skill Source<br/>Hermes / OpenClaw / GitHub]
    Installer[Skill Installer]
    Validator[Manifest Validator<br/>Pydantic + Schema Version]
    Registry[(Skill Registry<br/>data/skills.json)]
    Mapper[Permission Mapper<br/>agentskills.io -> JARVIS RiskLevel]
    ToolRegistry[ToolRegistry]
    Confirmation[ConfirmationFlow]
    Sandbox[Skill Sandbox<br/>Subprocess + Limits]
    Allowlist[WindowsAllowlist]
    Audit[(AuditLog)]
    Diag[DiagCenter 2.0]
    AgentRegistry[AgentRegistry]
    UI[Frontend Skill Manager]

    Catalog --> Installer
    Installer --> Validator
    Validator --> Mapper
    Mapper --> Registry
    Registry --> ToolRegistry
    ToolRegistry --> AgentRegistry
    ToolRegistry --> Confirmation
    Confirmation --> Sandbox
    Sandbox --> Allowlist
    Sandbox --> Audit
    Sandbox --> Diag
    Registry --> UI
    Diag --> UI
```

## Pydantic Model Class Diagram

```mermaid
classDiagram
    class SkillManifest {
      +str schema_version
      +str name
      +str version
      +str description
      +SkillAuthor author
      +str license
      +list~SkillPermission~ permissions
      +list~SkillInput~ inputs
      +list~SkillOutput~ outputs
      +list~SkillExample~ examples
      +list~str~ tags
      +SkillRuntime runtime
      +SkillSource source
    }
    class SkillAuthor { +str name +str url +str email }
    class SkillPermission { +str name +str scope +str access +bool required +str reason }
    class SkillInput { +str name +str type +bool required +str description +object default +list~str~ enum }
    class SkillOutput { +str name +str type +str description }
    class SkillExample { +str title +dict input +dict output }
    class SkillRuntime { +str type +str entrypoint +int timeout_seconds +int max_stdout_kb +bool network +list~str~ allowed_paths }
    class SkillSource { +str catalog +str url +str checksum +str installed_at }
    class InstalledSkill { +str id +SkillManifest manifest +str status +str risk_level +str installed_path +str previous_version_id +str installed_at +str revoked_at }

    SkillManifest --> SkillAuthor
    SkillManifest --> SkillPermission
    SkillManifest --> SkillInput
    SkillManifest --> SkillOutput
    SkillManifest --> SkillExample
    SkillManifest --> SkillRuntime
    SkillManifest --> SkillSource
    InstalledSkill --> SkillManifest
```

## Skill Installation Sequence

```mermaid
sequenceDiagram
    participant User
    participant API as JARVIS API
    participant Installer as SkillInstaller
    participant Validator as ManifestValidator
    participant Mapper as PermissionMapper
    participant Registry as SkillRegistry
    participant Audit as AuditLog
    participant Diag as DiagCenter

    User->>API: POST /skills/install {source}
    API->>Installer: fetch manifest/package
    Installer->>Validator: validate manifest schema
    Validator-->>Installer: valid manifest
    Installer->>Mapper: map permissions to RiskLevel
    Mapper-->>Installer: risk profile
    Installer->>Registry: write installed skill metadata
    Registry-->>Installer: installed skill id
    Installer->>Audit: SkillInstalled
    Installer->>Diag: run install health check
    Diag-->>Installer: health ok
    Installer-->>API: installed skill response
    API-->>User: ok + skill id + risk profile
```

## Skill Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant API as JARVIS API
    participant ToolRegistry
    participant Confirmation as ConfirmationFlow
    participant Sandbox
    participant Allowlist as WindowsAllowlist
    participant Audit as AuditLog
    participant Diag as DiagCenter

    User->>API: POST /skills/{id}/execute
    API->>ToolRegistry: resolve skill tool
    ToolRegistry->>ToolRegistry: check enabled + risk
    alt medium or high risk
        ToolRegistry->>Confirmation: create pending action
        Confirmation-->>User: approval required
        User->>Confirmation: approve action
    end
    Confirmation->>Sandbox: execute approved skill
    Sandbox->>Allowlist: validate filesystem access
    Allowlist-->>Sandbox: allowed / denied
    Sandbox->>Sandbox: spawn subprocess with limits
    alt success
        Sandbox->>Audit: SkillExecuted
        Sandbox-->>API: output
    else failure
        Sandbox->>Audit: SkillFailed
        Sandbox->>Diag: record failure and fix hint
        Sandbox-->>API: error response
    end
    API-->>User: result
```

## Permission Mapping

| agentskills.io Permission | Example Scope | JARVIS RiskLevel | Confirmation Required | Reason |
|---|---|---:|---:|---|
| `read:manifest` | own manifest metadata | low | No | No external data or side effect |
| `read:knowledge` | local indexed docs | low | No | Read-only, source-bound lookup |
| `read:file` | allowlisted workspace file | low | No | Allowed only through WindowsAllowlist |
| `read:screen_meta` | active window title, dimensions | medium | Optional policy | May expose sensitive local context |
| `write:file` | generate local output file | medium | Yes | Creates or changes local artifacts |
| `write:clipboard` | place text on clipboard | medium | Yes | Can leak or overwrite user context |
| `network:http_get` | source lookup | medium | Yes unless trusted source | Possible metadata leakage |
| `network:http_post` | submit data externally | high | Yes | Data exfiltration risk |
| `exec:subprocess` | run packaged command | high | Yes | Code execution boundary |
| `shell` | arbitrary shell | high | Yes, disabled by default | Privilege escalation and destructive risk |
| `desktop:click` | local UI click | high | Yes | Direct UI side effect |
| `desktop:type` | local UI typing | high | Yes | Can enter data into external apps |
| `email:draft` | create email draft | medium | Yes | Communication side effect |
| `email:send` | send email | high | Yes, disabled by default | External communication |
| `calendar:draft` | create event draft | medium | Yes | Scheduling side effect |
| `sap:draft_text` | generate offer text | medium | Yes | Business output but no system write |
| `sap:write` | write to SAP | high | Yes, disabled by default | Enterprise system side effect |

## Sandbox Model

Skills run outside the FastAPI backend process.

Default execution model:

- subprocess per execution
- sanitized environment
- no inherited credentials
- no shell by default
- explicit entrypoint only
- stdout/stderr captured with size limits
- non-zero exit codes treated as skill failures
- execution trace recorded in AuditLog

Default limits:

| Limit | Default |
|---|---:|
| Timeout | 30 seconds |
| Max stdout | 256 KB |
| Max stderr | 256 KB |
| Max input payload | 512 KB |
| Max output payload | 512 KB |
| Max concurrent skill executions | 2 |
| Network | disabled unless permission explicitly granted |
| Filesystem | WindowsAllowlist enforced |

Windows-specific note: strict CPU and memory accounting should use Windows Job Objects when available. Until then, JARVIS enforces timeout, process kill and child-process cleanup.

## Filesystem Whitelist

All file access resolves through WindowsAllowlist.

Rules:

- Relative paths resolve against the selected workspace.
- Symlinks are resolved before allowlist checks.
- Parent directory traversal is rejected.
- Writes outside the configured workspace are rejected.
- Runtime temp directories are unique per execution and deleted after completion unless diagnostics retention is enabled.

## Network Policy

Default network policy is deny.

Network can be enabled only when:

1. manifest declares a network permission
2. PermissionMapper maps it to medium or high risk
3. ConfirmationFlow grants approval
4. AuditLog records destination and reason

## AuditLog Integration

B7 adds these event types:

### SkillInstalled

Fields: `skill_id`, `skill_name`, `version`, `source_url`, `checksum`, `risk_level`, `permissions`, `installed_by`, `timestamp`.

### SkillExecuted

Fields: `skill_id`, `execution_id`, `risk_level`, `confirmation_id`, `duration_ms`, `exit_code`, `allowed_paths`, `network_enabled`, `timestamp`.

### SkillFailed

Fields: `skill_id`, `execution_id`, `failure_type`, `message`, `diag_hint`, `timestamp`.

### SkillRevoked

Fields: `skill_id`, `skill_name`, `version`, `reason`, `revoked_by`, `timestamp`.

## Rollback Strategy

Each installed skill version is immutable.

```text
data/skills/
  installed/
    vde-lookup/
      1.0.0/
        manifest.yml
        package/
      1.1.0/
        manifest.yml
        package/
  registry.json
```

Rollback rules:

1. Installing a new version does not delete the previous version.
2. Registry points `active_version` to the current version.
3. Rollback switches `active_version` to a previous verified version.
4. Rollback emits AuditLog event `SkillInstalled` with reason `rollback`.
5. Revocation sets status to `revoked` and prevents execution.
6. Revoked skills may remain on disk for forensics but cannot run.
7. Optional cleanup can purge revoked package files after explicit confirmation.

## API Surface

```text
GET    /skills/compat/status
GET    /skills/compat/schema
GET    /skills/installed
GET    /skills/installed/{skill_id}
POST   /skills/install
POST   /skills/{skill_id}/execute
POST   /skills/{skill_id}/revoke
POST   /skills/{skill_id}/rollback
GET    /skills/{skill_id}/audit
GET    /diagnostics/skills
```

## Failure Handling

Every failure returns:

```json
{
  "ok": false,
  "error": "stable_error_code",
  "message": "human-readable message",
  "diag_hint": "suggested next step",
  "audit_id": "optional audit event id"
}
```

Stable errors:

- `manifest_invalid`
- `permission_denied`
- `confirmation_required`
- `sandbox_timeout`
- `filesystem_denied`
- `skill_revoked`
- `checksum_mismatch`

## Compatibility Principles

JARVIS implements interface compatibility, not code compatibility.

Allowed:

- compatible manifest parsing
- manifest validation
- user-installed skill package execution
- compatibility documentation
- links to compatible catalogs

Not allowed:

- copying OpenJarvis code
- copying Hermes Agent or OpenClaw skill code into this repository
- bundling third-party skills without license review
- weakening JARVIS security rules for compatibility
