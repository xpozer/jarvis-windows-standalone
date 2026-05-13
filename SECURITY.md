# SECURITY.md

# Security Policy

JARVIS is a local-first Windows standalone assistant. Security decisions must protect local files, local credentials, industrial work context and user-controlled execution.

This policy covers the main project and the planned B7 SkillCompat and B8 IndustrialPlugin extensions.

## Supported Versions

| Version | Support Status |
|---|---|
| B7 and B8 development branches | Security review required before merge |
| B6.5.1 and newer B6 builds | Supported |
| B6.5.0 | Limited support |
| Older than B6.5.0 | Not supported |

Security fixes are prioritized for the current stable release and active development branches.

## Reporting a Vulnerability

Please do not report security vulnerabilities as public GitHub issues.

Contact:

```text
security@julien-negro.local
```

If this address is not active yet, use a private contact path to the repository owner.

Please include:

- affected version or branch
- affected area: backend, frontend, installer, voice, skills, plugin, diagnostics
- reproduction steps
- expected impact
- available logs without secrets
- suggested fix, if known

## Core Security Principles

- Local-first by default.
- No external telemetry by default.
- Microphone default off.
- Push-to-talk as the safe voice baseline.
- ToolRegistry must keep explicit RiskLevels.
- Medium and high-risk actions must go through ConfirmationFlow.
- AuditLog must record security-relevant actions.
- WindowsAllowlist must protect local filesystem access.
- Secrets and private runtime files must never be committed.

## Threat Model for Skill Execution

### Threat: Malicious Skill

A skill may attempt to read private files, call external services, write dangerous output or disguise behavior behind a harmless manifest.

Mitigations:

- Manifest validation before installation.
- Permission-to-RiskLevel mapping.
- Subprocess isolation.
- No in-process execution of untrusted skill code.
- No network access by default.
- WindowsAllowlist for all filesystem access.
- AuditLog events for install, execution, failure and revocation.
- Revocation support.

### Threat: Privilege Escalation

A skill may attempt to run shell commands, spawn child processes or access Windows resources outside its intended scope.

Mitigations:

- No raw shell by default.
- Subprocess entrypoint must be explicit.
- Environment is sanitized.
- Skills run without administrative elevation.
- High-risk execution requires explicit confirmation.
- WindowsAllowlist denies paths outside configured workspaces.
- DiagCenter records blocked execution attempts.

### Threat: Data Exfiltration

A skill may attempt to send local work data, customer data, credentials or private notes to an external destination.

Mitigations:

- Network disabled by default.
- External network permissions map to medium or high risk.
- Network destination and reason must be recorded in AuditLog.
- Secrets are not injected into skill environments by default.
- Skill output must not contain hidden upload instructions.
- Security review required for any skill that uses network permissions.

### Threat: Resource Exhaustion

A skill may consume CPU, memory, disk space or produce huge stdout/stderr output.

Mitigations:

- Execution timeout.
- stdout and stderr size limits.
- input and output payload size limits.
- concurrent execution limits.
- temporary execution directory cleanup.
- best-effort child process termination.
- future Windows Job Object support for stricter limits.

### Threat: Norm or Compliance Abuse

A B8 industrial skill may include protected norm text or present workflow guidance as legally binding advice.

Mitigations:

- No protected VDE, DIN, Beuth or paid standard text in source code, tests, examples or fixtures.
- Norm index contains metadata and source links only.
- Generated output must show assumptions and review warnings.
- Compliance checks in CI for long copied passages and banned fixture patterns.
- Human review required for compliance-sensitive PRs.

## RiskLevel Policy

| RiskLevel | Meaning | Confirmation |
|---|---|---|
| low | Read-only or local calculation without side effects | Not required by default |
| medium | Draft generation, local writes, clipboard, external lookup | Required unless explicitly whitelisted |
| high | Shell, desktop control, external submit, SAP write, email send | Required and disabled by default unless specifically implemented |

## B7 Skill Execution Audit Events

The following events are required:

- `SkillInstalled`
- `SkillExecuted`
- `SkillFailed`
- `SkillRevoked`

## B8 Industrial Plugin Audit Events

Recommended events:

- `IndustrialSkillExecuted`
- `IndustrialSkillFailed`
- `IndustrialDraftGenerated`
- `NormIndexUpdated`

## Sensitive Data Handling

Do not commit:

```text
.env
*.local.json
logs/
audit/
knowledge_index/
data/
*.log
*.key
*.pem
*.pfx
*.crt
*.token
```

Do not include customer names, real SAP order data, live credentials or private operating context in examples.

## Voice Security

The microphone remains off by default.

Wake-word detection may only be introduced when:

- it is optional
- it is visibly indicated in the UI
- it can be disabled with one action
- it does not transmit raw audio externally by default

## Installer and Downloads

Installer scripts may download dependencies only from known sources. External downloads should use SHA256 verification where practical.

## Responsible Disclosure

Please allow reasonable time for investigation and correction before public disclosure. The goal is to protect users and maintainers while fixing the issue cleanly.
