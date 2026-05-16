# Release ZIP Workflow

This workflow builds a clean release ZIP for GitHub Releases.

## Current public release principle

The public release story should track the **current product phase**, not only the historical build line.

At the moment, JARVIS is in **B12 All-Day Assistant hardening and polish**. A release should therefore explain:

- what a user can do today
- what became more coherent since earlier foundations
- what is still being hardened
- which artifact is the recommended download path

## Local test build

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\maintenance\build-release-zip.ps1 -TagName "B12.local" -SkipFrontendBuild
```

Without `-SkipFrontendBuild`, the script installs frontend dependencies and rebuilds `frontend/dist`.

## GitHub Release

A release is started by a Git tag:

```powershell
git tag <tag>
git push origin <tag>
```

The workflow generates:

```text
release/jarvis-windows-standalone-<tag>.zip
release/jarvis-windows-standalone-<tag>.zip.sha256.txt
release/release-manifest-<tag>.json
```

## Package contents

The ZIP uses tracked repository files plus the built frontend folder `frontend/dist`.

Deliberately excluded:

```text
.git
.github
node_modules
.venv
logs
audit
data
runtime
cache
local_data
knowledge_index
release
artifacts
.env
config/lifeos.json
```

Root runtime folders such as `data`, `runtime`, `cache`, `logs`, `backups`, `exports`, and `updates` stay out of release packages. Source folders such as `frontend/src/features/runtime` remain included.

## Public release checklist

Before publishing a release:

1. Confirm README, PROJECT_STATUS, and ROADMAP reflect the current phase.
2. Confirm the recommended download path matches the available artifact.
3. Verify the package excludes private runtime data and local configuration.
4. Prefer a user-facing release note over a raw changelog dump.
5. Include screenshots or demos when available.
