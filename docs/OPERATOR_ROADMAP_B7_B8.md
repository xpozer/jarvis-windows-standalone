# B7 SkillCompat and B8 IndustrialPlugin Roadmap

This document extends the existing JARVIS Operator Roadmap with two strategic ecosystem blocks.

JARVIS keeps its local first Windows standalone advantage. The new direction uses compatibility and external distribution instead of copying code or building a separate public platform from zero.

## Strategy

Two expansion paths run in parallel.

| Lever | Goal | Result |
|---|---|---|
| B7 SkillCompat agentskills.io | Load and execute skills that follow an open skill interface | JARVIS can use public skill ecosystems through controlled compatibility |
| B8 IndustrialPlugin OpenJarvis Skill Pack | **LOW PRIORITY** — Publish industrial modules as a separate skill pack | Parked until B7 SkillCompat is stable; industrial content (VDE, SAP, LNW, Cable Calc) is too job-specific for broad user base |

## B7 SkillCompat agentskills.io

Goal: add compatibility with open skill ecosystems while keeping JARVIS security, auditing and local execution control.

Principle:

JARVIS will not copy code from Hermes, OpenClaw, OpenJarvis or other external projects. The implementation target is interface compatibility, manifest parsing and controlled local execution through the existing JARVIS runtime model.

### Tasks

- Study the public agentskills.io specification
- Define the supported manifest fields for the first compatibility layer
- Create `src/skills/`
- Implement `skill_manifest.py` with Pydantic models
- Implement `skill_loader.py` for YAML and JSON manifest parsing
- Implement `skill_registry.py` aligned with the existing ToolRegistry pattern
- Map skill permissions to JARVIS RiskLevels
- Add low, medium and high risk classification for imported skills
- Add Hermes style import adapter
- Add OpenClaw style import adapter
- Add cache directory for installed skills
- Add sandbox execution boundary for skill runs
- Connect skill installation and execution to AuditLog
- Add CLI command `jarvis skill install <source>`
- Add CLI command `jarvis skill list`
- Add CLI command `jarvis skill inspect <name>`
- Add unit tests for manifest parsing
- Add unit tests for permission to RiskLevel mapping
- Add an example local skill as smoke test
- Document limitations of the first compatibility layer

### Acceptance criteria

- A local example skill can be loaded from YAML
- A local example skill can be loaded from JSON
- Invalid manifests fail with readable validation errors
- Skill permissions are mapped to visible RiskLevels
- Skill installation writes an AuditLog entry
- No protected third party code is copied into this repository

### Security rules

- Imported skills are disabled by default until inspected
- Skill permissions must be visible before activation
- Write capable skills require approval gates
- Installed skill metadata is written to AuditLog
- External skill execution must stay sandboxed
- No skill may bypass ToolRegistry or RiskLevel handling

## B8 IndustrialPlugin OpenJarvis Skill Pack

> **Status: LOW PRIORITY / PARKED** — B8 enthaelt job-spezifische Inhalte (VDE, SAP, Leistungsnachweis, Cable Calc, IM Quizmaster) die fuer eine breite Nutzerbasis nicht relevant sind. Wiederaufnahme erst nach B7 SkillCompat und nur wenn allgemeine Inhalte dominieren.

Goal: publish the industrial domain modules as a separate public repository that can be used by OpenJarvis users and by JARVIS native installations.

Target repository:

```text
jarvis-industrial-de
```

Initial modules:

- VDE Lookup
- SAP Offer Builder
- Leistungsnachweis Generator
- Cable Calc
- IM Quizmaster for BwHa, MIKP, ZIB and NTG

### Tasks

- Design plugin repository structure
- Add `pyproject.toml` for installable package usage
- Add skill manifest for VDE Lookup
- Add skill manifest for SAP Offer Builder
- Add skill manifest for Leistungsnachweis Generator
- Add skill manifest for Cable Calc
- Add skill manifest for IM Quizmaster
- Add example configuration files
- Test installation with OpenJarvis
- Test installation with JARVIS native SkillCompat
- Add README in English
- Add screenshots for the public README
- Add usage examples for industrial electrical work planning
- Add safety note for VDE and DGUV content
- Avoid copying protected standard texts
- Keep references structural and source based only

### Acceptance criteria

- The package can be installed as a Python package
- The skill manifests are readable by JARVIS SkillCompat
- The skill pack can be presented to OpenJarvis users
- The README clearly explains the target audience
- The README states that the pack works as OpenJarvis skill pack and JARVIS native plugin

## Planned industrial skills

| Skill | Scope | RiskLevel |
|---|---|---|
| VDE Lookup | Structured references, topic lookup and safe explanation scaffolding without protected norm text | low |
| SAP Offer Builder | Offer text drafting, scope structure and norm reference placeholders | medium |
| Leistungsnachweis Generator | LNW structure, work description drafts and customer readable summaries | medium |
| Cable Calc | Calculation helper for cable sizing, voltage drop and documentation prompts | medium |
| IM Quizmaster | Training questions for BwHa, MIKP, ZIB and NTG | low |

## Safety and licensing rules

- MIT remains the project license unless explicitly changed later
- No protected norm text is copied into the repository
- VDE and DGUV related functions provide structure, references and workflow support only
- Third party projects may be acknowledged for inspiration or interface compatibility
- External code is not copied without explicit license review
- Skill execution must remain visible, auditable and risk classified

## Next implementation step

The next implementation step is B7 foundation:

- create `src/skills/`
- add manifest models
- add loader
- add registry
- add smoke skill
- add unit tests
