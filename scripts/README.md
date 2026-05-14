# Scripts

The `scripts/` directory contains Windows operation, installer, maintenance and development helpers.

Root `.bat` files should stay small. They should call scripts from this directory instead of containing complex logic themselves.

## Directory map

| Path | Purpose |
|---|---|
| `install/` | installation, first setup, repair and product installer logic |
| `maintenance/` | update checks, self-checks and maintenance helpers |
| `dev/` | development startup helpers |
| `lib/` | shared PowerShell helpers |

## End-user entrypoints

Only these files should stay visible in the repository root:

```text
INSTALL_JARVIS.bat
START_JARVIS.bat
UPDATE_JARVIS.bat
UNINSTALL_JARVIS.bat
DIAGNOSE.bat
REPAIR.bat
```

All other script logic belongs under `scripts/`.

## Installer principles

Installer and maintenance scripts should:

- work on a clean Windows machine where possible
- use `-ExecutionPolicy Bypass` only for the launched script scope
- explain failures in normal user language
- avoid requiring a GitHub token for public release updates
- never write secrets to logs
- validate paths before deleting or overwriting files
- keep repair steps reversible where possible

## Testing checklist

Before changing installer or maintenance logic, test on Windows:

```powershell
.\DIAGNOSE.bat
.\REPAIR.bat
.\START_JARVIS.bat
```

For release-related scripts, test both:

- public GitHub release path without token
- optional token path for private or higher-limit access

## Safety warning

Do not move or rename installer files without checking all root `.bat` wrappers and documentation links.