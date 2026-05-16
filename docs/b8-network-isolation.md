# B8 SkillCompat — Network Isolation and Offline Runner Boundary

## Current State

JARVIS B8 M2 implements a software-level offline default for skill execution:

- Skill manifests declare `runtime.network: false` by default.
- The subprocess runner does not inject proxy or network credentials.
- Skills that declare network permissions require `risk_level: medium` or higher, triggering ConfirmationFlow.

**OS-level network isolation is not yet enforced.** A skill subprocess that imports a networking library (e.g., `urllib`, `requests`) can still reach the network unless the Windows Firewall explicitly blocks the Python runtime.

## Recommended Hardening (Future)

For production deployments where untrusted skills are installed, apply one or more of the following:

### Option 1 — Windows Firewall Rule (per-process)

Block outbound TCP for the skill runner process:

```powershell
# Block Python (used by skill subprocesses) from making outbound connections
New-NetFirewallRule -DisplayName "JARVIS Skill Sandbox — block outbound" `
  -Direction Outbound `
  -Program "C:\Users\<you>\AppData\Local\Programs\Python\Python311\python.exe" `
  -Action Block `
  -Profile Private,Public
```

**Limitation:** This blocks ALL Python subprocesses, including JARVIS itself. Use only in
isolated environments or with a dedicated sandboxed Python runtime.

### Option 2 — Dedicated Sandboxed Python

Install a second Python runtime solely for skill execution:

1. Install Python to `C:\JARVIS\sandbox-python\`
2. Set `JARVIS_SKILL_PYTHON = "C:\JARVIS\sandbox-python\python.exe"` in settings
3. Apply the Windows Firewall rule to `sandbox-python\python.exe` only

The main JARVIS backend continues using the default Python without firewall restrictions.

### Option 3 — Windows Sandbox or Hyper-V Container (Highest Isolation)

For maximum isolation, run skill subprocesses inside a Windows Sandbox container.
This requires Windows 11 Pro or Enterprise with Virtualization enabled.

```powershell
# Enable Windows Sandbox
Enable-WindowsOptionalFeature -Online -FeatureName "Containers-DisposableClientVM"
```

Skills would be executed via a sandbox launcher that maps only the allowed directories
into the container. This is the most secure option but adds significant latency per call.

## Current Documented Boundary

Until OS-level isolation is implemented, the enforceable boundary is:

| Boundary | Enforced |
|---|---|
| `shell=False` in subprocess | YES — always |
| Entrypoint path in WindowsAllowlist | YES |
| Timeout enforcement | YES |
| stdout/stderr size limits | YES |
| Outbound network connections | NO (software default only) |
| File writes outside allowed paths | Partial (WindowsAllowlist at API level) |

**Recommendation:** Only install skills from trusted sources. Review the manifest
`permissions` field before installing. Use the Skill Catalog health check to monitor
installed skill status.

## Risk Mitigation Without OS Isolation

- AuditLog records every `SkillExecuted` event with entrypoint, duration and exit code
- ConfirmationFlow gates medium and high-risk skills
- Revoke any skill immediately via `POST /skills/compat/{id}/revoke`
- The DiagCenter health endpoint `GET /skills/compat/{id}/health` checks path and entrypoint validity
