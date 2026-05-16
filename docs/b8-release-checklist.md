# B8 SkillCompat Release Checklist

Use this checklist before tagging a B8 release.

## Backend

- [ ] All B8 M1, M2, M3 milestones merged to main
- [ ] `GET /skills/compat/installed` returns correct shape
- [ ] `POST /skills/compat/install` validates and rejects invalid manifests with stable error codes
- [ ] `POST /skills/compat/install-from-url` downloads, verifies SHA256 and installs
- [ ] `POST /skills/compat/{id}/execute` runs skill in subprocess with timeout
- [ ] `POST /skills/compat/{id}/revoke` sets status to revoked and blocks execution
- [ ] `POST /skills/compat/{id}/rollback` restores a revoked skill
- [ ] `GET /skills/compat/{id}/health` returns health status with path/entrypoint checks
- [ ] AuditLog records: `SkillInstalled`, `SkillExecuted`, `SkillFailed`, `SkillRevoked`
- [ ] WindowsAllowlist path validation applied before execution
- [ ] ConfirmationFlow triggered for medium/high risk skill execution
- [ ] Timeout enforced (default 30 s), stdout/stderr captured and size-limited
- [ ] `shell=False` enforced in subprocess wrapper

## Frontend

- [ ] Skill Catalog page shows all installed skills
- [ ] Health status shown per skill
- [ ] Revoke and Rollback buttons work and refresh the list
- [ ] Install from URL form validates and shows errors inline

## CI

- [ ] `skill-validation.yml` runs on PRs to `src/skills/community/**`
- [ ] At least one valid community skill manifest passes validation
- [ ] Manifest with missing required fields fails CI

## Documentation

- [ ] `docs/b8-compat-notes.md` covers Hermes Agent and OpenClaw differences
- [ ] `docs/b8-release-checklist.md` is reviewed and complete (this file)
- [ ] Contributor guide references the manifest format and CI workflow

## Smoke Test

Run these before tagging:

```bash
# Install a valid manifest
curl -s -X POST http://localhost:8000/skills/compat/install \
  -H "Content-Type: application/json" \
  -d '{"manifest": {"name":"smoke-test","version":"0.1.0","description":"smoke","license":"MIT","permissions":[],"inputs":{},"outputs":{},"examples":[],"tags":["test"]}}'

# List installed
curl -s http://localhost:8000/skills/compat/installed

# Health
curl -s http://localhost:8000/skills/compat/smoke-test/health

# Revoke
curl -s -X POST http://localhost:8000/skills/compat/smoke-test/revoke

# Rollback
curl -s -X POST http://localhost:8000/skills/compat/smoke-test/rollback
```
