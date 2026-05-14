# Tests

The `tests/` directory contains automated checks for JARVIS.

Tests protect the core safety model:

- AgentRegistry behavior
- ToolRegistry behavior
- RiskLevel mapping
- ConfirmationFlow
- AuditLog events
- DiagCenter behavior
- WindowsAllowlist boundaries
- installer and runtime stability

## Run tests

From the repository root:

```powershell
pytest
```

Backend-focused tests:

```powershell
pytest tests/backend
```

Run with coverage if coverage tooling is installed:

```powershell
pytest --cov=backend --cov=jarvis --cov-report=term-missing
```

## Test expectations

New code should include:

- success path tests
- failure path tests
- security boundary tests where applicable
- regression tests for fixed bugs
- clear fixtures without private data

## B7 Everyday Operator test focus

B7 features should add tests for:

- first-run setup state
- microphone and dictation status handling
- document ingestion boundaries
- source-linked answer output
- Approval Center decisions
- memory edit/delete/forget behavior
- plain-language DiagCenter messages

## B8/B9 skill test focus

Skill and plugin work should add tests for:

- manifest validation
- permission-to-RiskLevel mapping
- sandbox timeout behavior
- blocked filesystem access
- AuditLog event emission
- protected norm text absence for industrial examples

## No private data

Never put real customer data, tokens, local private paths, live SAP identifiers or private documents into fixtures.