# Contributing to JARVIS Windows Standalone

Thank you for contributing to JARVIS. The project is a local-first Windows AI operator for everyday PC work, with a safety model designed to keep actions inspectable, bounded, and reviewable.

Contributions should preserve the core product identity:

- local-first by default
- microphone off until the user enables it
- explicit RiskLevels for tools and actions
- ConfirmationFlow before side effects
- AuditLog coverage for important actions
- WindowsAllowlist boundaries for local filesystem access

## Branch Strategy

| Branch | Purpose |
|---|---|
| `main` | Stable branch. Only reviewed changes and releases. |
| `develop` | Integration branch for upcoming releases. |
| `feature/B7-*` | Everyday Operator work. |
| `feature/B8-*` | Skill compatibility work. |
| `feature/B9-*` | Industrial plugin work. |
| `feature/*` | General features. |
| `fix/*` | Bug fixes. |
| `docs/*` | Documentation changes. |
| `chore/*` | Maintenance, structure, tooling. |

Recommended flow:

```powershell
git checkout develop
git pull
git checkout -b feature/B8-skill-manifest-validator
```

## Commit Convention

Use Conventional Commits. Commit messages may use German wording after the type, but the type prefix must stay conventional.

Examples:

```text
feat: add skill manifest validator
fix: repair Windows installer path detection
docs: expand B9 industrial plugin architecture
test: add sandbox timeout coverage
security: enforce WindowsAllowlist for skill execution
```

Allowed types:

| Type | Use |
|---|---|
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation |
| `refactor` | Code restructuring without behavior change |
| `test` | Tests |
| `chore` | Maintenance and tooling |
| `ci` | GitHub Actions and automation |
| `security` | Security-relevant change |

## Local Development

### Backend

```powershell
py -3.11 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -e .[dev]
```

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

## Code Style

### Python

Use Ruff and Black:

```powershell
ruff check .
black --check .
```

### TypeScript

Use the frontend tooling:

```powershell
cd frontend
npm run typecheck
npm run build
```

## Test Requirements

New backend modules require Pytest coverage.

Minimum expectation for newly added modules:

- unit tests for validation logic
- failure-path tests
- security-boundary tests where applicable
- at least 80 percent coverage for newly added modules

Recommended command:

```powershell
pytest --cov=jarvis --cov=backend --cov-report=term-missing
```

## Pull Requests

Pull requests should include:

- clear summary
- roadmap block assignment where relevant
- executed tests
- risk level
- AuditLog changes, if applicable
- security impact, if applicable
- documentation updates
- breaking changes, if any

Use `.github/pull_request_template.md`.

## Skill and Plugin Contributions

Skill and plugin contributions must not weaken the JARVIS safety model.

Required for related PRs:

- every skill permission maps to a JARVIS RiskLevel
- medium and high-risk execution requires ConfirmationFlow
- untrusted skill code is never executed in-process
- filesystem access goes through WindowsAllowlist
- skill lifecycle actions write AuditLog events
- DiagCenter receives actionable failure details

Do not copy code from OpenJarvis, Hermes Agent, OpenClaw, or other projects without explicit license review.

## Industrial Skill Submission Guide

External contributors may submit industrial skills for the planned `jarvis-industrial-de` plugin line.

A skill submission must include:

- skill manifest
- clear description
- inputs and outputs
- RiskLevel
- required permissions
- examples in German or English
- smoke test
- compliance note if the skill touches norms or regulated workflows

Industrial skill rules:

- no protected VDE, DIN, Beuth, or paid standard text
- no real customer data
- no live SAP order data
- no direct SAP write action without explicit high-risk approval design
- no automatic LNW signing or submission
- no cloud lock-in

Recommended initial industrial skills:

- `vde-lookup`
- `sap-offer-builder`
- `lnw-generator`
- `cable-calc`
- `im-quizmaster`

## Documentation Requirements

Update documentation when behavior changes.

Check these files where relevant:

- `README.md`
- `ROADMAP.md`
- `CHANGELOG.md`
- `PROJECT_STATUS.md`
- `SECURITY.md`
- `NOTICE.md`

## Security Rules

Never commit:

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

Voice-related contributions must keep microphone default off.

Skill and plugin contributions must preserve RiskLevels, ConfirmationFlow, AuditLog, and WindowsAllowlist.
