# CONTRIBUTING.md

# Contributing to JARVIS Windows Standalone

Thank you for contributing to JARVIS. The project is a local-first Windows standalone assistant with industrial workflow focus. Contributions must preserve the core product identity: AgentRegistry, ToolRegistry with RiskLevels, ConfirmationFlow, AuditLog, DiagCenter 2.0 and WindowsAllowlist.

## Branch Strategy

| Branch | Purpose |
|---|---|
| `main` | Stable branch. Only reviewed changes and releases. |
| `develop` | Integration branch for upcoming releases. |
| `feature/B7-*` | SkillCompat work. |
| `feature/B8-*` | IndustrialPlugin work. |
| `feature/*` | General features. |
| `fix/*` | Bug fixes. |
| `docs/*` | Documentation changes. |
| `chore/*` | Maintenance, structure, tooling. |

Recommended flow:

```powershell
git checkout develop
git pull
git checkout -b feature/B7-skill-manifest-validator
```

## Commit Convention

Use Conventional Commits. Commit messages may use German wording after the type, but the type prefix must stay conventional.

Examples:

```text
feat: add skill manifest validator
fix: repair Windows installer path detection
docs: expand B8 industrial plugin architecture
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
npm run lint
npm run typecheck
npm run build
```

If ESLint or Prettier configuration changes, document the reason in the PR.

## Test Requirements

New backend modules require Pytest coverage.

Minimum expectation for new B7/B8 modules:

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
- block assignment B1 to B8
- executed tests
- risk level
- AuditLog changes, if applicable
- security impact, if applicable
- documentation updates
- breaking changes, if any

Use `.github/pull_request_template.md`.

## B7 SkillCompat Contributions

B7 contributions must not weaken the JARVIS safety model.

Required for B7 PRs:

- every skill permission maps to a JARVIS RiskLevel
- medium/high-risk execution requires ConfirmationFlow
- untrusted skill code is never executed in-process
- filesystem access goes through WindowsAllowlist
- skill lifecycle actions write AuditLog events
- DiagCenter receives actionable failure details

Do not copy code from OpenJarvis, Hermes Agent, OpenClaw or other projects without explicit license review.

## B8 Industrial Skill Submission Guide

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

- no protected VDE, DIN, Beuth or paid standard text
- no real customer data
- no live SAP order data
- no direct SAP write action without explicit high-risk approval design
- no automatic LNW signing or submission
- no cloud lock-in

Recommended initial B8 skills:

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
- `docs/architecture/B7_SKILLCOMPAT.md`
- `docs/architecture/B8_INDUSTRIAL_PLUGIN.md`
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

Skill and plugin contributions must preserve RiskLevels, ConfirmationFlow, AuditLog and WindowsAllowlist.
