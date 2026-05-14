# B8 IndustrialPlugin Architecture

B8 defines `jarvis-industrial-de`, a separate industrial skill repository distributed in two formats:

1. OpenJarvis-compatible skill pack
2. JARVIS-native plugin

The repository must preserve JARVIS principles:

- no protected norm text in code
- source-linked industrial references
- auditable outputs
- explicit RiskLevels
- draft-only business documents unless confirmed by the user
- German-first workflows with English metadata

## Repository Structure

```text
jarvis-industrial-de/
├─ README.md
├─ LICENSE
├─ NOTICE.md
├─ SECURITY.md
├─ CONTRIBUTING.md
├─ CHANGELOG.md
├─ ROADMAP.md
├─ pyproject.toml
├─ package.json
├─ src/
│  ├─ openjarvis_skill_pack/
│  │  ├─ manifest.yml
│  │  └─ skills/
│  │     ├─ vde-lookup/
│  │     ├─ sap-offer-builder/
│  │     ├─ lnw-generator/
│  │     ├─ cable-calc/
│  │     └─ im-quizmaster/
│  ├─ jarvis_native_plugin/
│  │  ├─ plugin.yml
│  │  ├─ registry.py
│  │  ├─ adapters/
│  │  │  ├─ jarvis_tool_adapter.py
│  │  │  └─ risk_mapper.py
│  │  └─ skills/
│  │     ├─ vde_lookup.py
│  │     ├─ sap_offer_builder.py
│  │     ├─ lnw_generator.py
│  │     ├─ cable_calc.py
│  │     └─ im_quizmaster.py
│  ├─ shared/
│  │  ├─ manifests/
│  │  ├─ localization/
│  │  │  ├─ de.yml
│  │  │  └─ en.yml
│  │  ├─ norm_index/
│  │  │  ├─ vde_index.yml
│  │  │  ├─ dguv_index.yml
│  │  │  └─ sources.yml
│  │  └─ compliance/
│  │     ├─ norm_content_policy.md
│  │     └─ source_reference_policy.md
├─ tests/
├─ examples/
│  ├─ de/
│  └─ en/
├─ docs/
└─ .github/
```

## Dual Distribution Strategy

### OpenJarvis-Compatible Skill Pack

Purpose:

- reach OpenJarvis users
- provide discoverable industrial skills
- keep implementation independent from OpenJarvis code
- use interface-compatible manifests

Example installation command:

```text
openjarvis skill install github:xpozer/jarvis-industrial-de/openjarvis_skill_pack
```

Assumption: the exact OpenJarvis command may change. The plugin repository must document the tested command and a manual fallback.

### JARVIS-Native Plugin

Purpose:

- preserve full JARVIS safety model
- map skills into ToolRegistry
- preserve RiskLevels and ConfirmationFlow
- use AuditLog and DiagCenter
- enforce WindowsAllowlist

Example installation path:

```text
JARVIS -> Plugin Manager -> Install from GitHub URL
```

Native plugin metadata adds:

- JARVIS RiskLevel metadata
- audit event names
- DiagCenter checks
- WindowsAllowlist path rules
- German industrial templates

## Skill Manifest Template

```yaml
schema_version: "1.0"
name: "skill-name"
version: "1.0.0"
description: "Short skill description."
author:
  name: "JARVIS Industrial Contributors"
  url: "https://github.com/xpozer/jarvis-industrial-de"
license: "MIT"
risk_level: "low"
permissions:
  - name: "read:knowledge"
    scope: "norm-index"
    access: "read"
    required: true
    reason: "Read source-linked norm metadata."
inputs:
  - name: "query"
    type: "string"
    required: true
    description: "User request."
outputs:
  - name: "result"
    type: "markdown"
    description: "Structured result."
examples:
  - title: "Basic example"
    input:
      query: "Find VDE references for socket testing."
    output:
      result: "Structured source-linked guidance."
tags:
  - "industrial"
  - "electrical"
  - "german"
runtime:
  type: "python"
  entrypoint: "handler.py"
  timeout_seconds: 30
  network: false
```

## Module Data Flow: vde-lookup

```mermaid
flowchart LR
    Input[User Query] --> Parser[Intent Parser]
    Parser --> Index[Norm Metadata Index]
    Index --> SourceLinks[VDE / Beuth / DGUV Source References]
    SourceLinks --> Response[Structured Guidance]
    Response --> Compliance[Compliance Notice]
    Compliance --> Output[Markdown Output]
```

Rules:

- no copyrighted norm text
- only metadata, section labels, user-provided notes and source links
- final interpretation requires qualified professional review

## Module Data Flow: sap-offer-builder

```mermaid
flowchart LR
    Input[Work Scope] --> Classifier[Offer Scope Classifier]
    Classifier --> Templates[SAP Text Templates]
    Templates --> Risk[Medium Risk Draft Output]
    Risk --> Review[User Review Required]
    Review --> Output[SAP-Compatible Offer Text]
```

Rules:

- draft text only
- no SAP write operation
- assumptions and missing information must be visible
- confirmation required before external use in JARVIS-native runtime

## Module Data Flow: lnw-generator

```mermaid
flowchart LR
    Input[Work Performed + Hours + Location] --> Validator[Required Field Check]
    Validator --> Draft[Performance Record Draft]
    Draft --> Risk[Medium Risk]
    Risk --> Review[User Review Required]
    Review --> Output[LNW Draft Markdown]
```

Rules:

- draft only
- no automatic signing
- no automatic submission
- missing fields must be shown clearly

## Module Data Flow: cable-calc

```mermaid
flowchart LR
    Input[Load + Length + Material + Voltage] --> Calc[Calculation Engine]
    Calc --> Assumptions[Assumptions and Formula Values]
    Assumptions --> Warnings[Technical Review Warnings]
    Warnings --> Output[Calculation Report]
```

Rules:

- low risk if read-only
- formulas, assumptions and units must be visible
- final cable sizing requires applicable standard review

## Module Data Flow: im-quizmaster

```mermaid
flowchart LR
    Input[Subject + Difficulty] --> Bank[Question Bank]
    Bank --> Session[Quiz Session]
    Session --> Feedback[Answer Feedback]
    Feedback --> Cards[Learning Cards]
    Cards --> Output[Study Report]
```

Rules:

- low risk
- supports BwHa, MIKP, ZIB and NTG
- no exam pass promise
- can generate learning cards from wrong answers

## Compliance Notes for VDE / DIN / DGUV Content

The repository must not include protected norm text.

Allowed:

- standard identifiers
- public source links
- section numbers if publicly referenceable
- metadata
- user-created summaries
- user-provided local notes
- references to VDE Verlag, Beuth and DGUV sources
- placeholders for customer-owned local documentation

Not allowed:

- copied VDE / DIN / Beuth text
- copied tables from paid standards
- copied commentary from protected publications
- hidden extracted text in fixtures
- test snapshots containing protected text
- generated outputs that quote protected norm passages

Required output notice:

```text
This skill provides structured working guidance and source references. It does not reproduce protected standard text and does not replace qualified professional review or access to the official publication.
```

## Localization

Languages:

- German: primary workflow language
- English: metadata, contributor docs and ecosystem distribution

Localization example:

```yaml
de:
  vde_lookup:
    title: "VDE Nachschlagehilfe"
    disclaimer: "Keine Wiedergabe geschuetzter Normentexte."
en:
  vde_lookup:
    title: "VDE Lookup"
    disclaimer: "No protected standard text is reproduced."
```

Rules:

- manifest `description` should be English
- skill output can be German by default
- every module must support `language: de|en`
- German examples must avoid customer names
- English examples must be understandable for OpenJarvis users

## Norm Index Update Mechanism

Norm index files contain metadata only.

```yaml
version: "2026.05"
updated_at: "2026-05-10"
sources:
  - id: "vde-0100-600"
    title: "DIN VDE 0100-600"
    publisher: "VDE Verlag"
    source_url: "https://www.vde-verlag.de/"
    category: "verification"
    language: "de"
    notes:
      - "Metadata only. No protected text included."
```

Update process:

1. Maintainer opens a norm index update PR.
2. CI checks for banned long text patterns.
3. CI verifies required source fields.
4. Reviewer confirms no protected content was added.
5. CHANGELOG records the index update.
6. Release tag publishes updated index.

DiagCenter checks:

- index age
- missing source URLs
- invalid publisher
- protected text heuristic
- duplicate identifiers

## Native JARVIS Integration

```yaml
plugin:
  id: "jarvis-industrial-de"
  version: "1.0.0"
  risk_policy: "jarvis"
  audit_namespace: "industrial"
  tools:
    - id: "industrial.vde_lookup"
      risk_level: "low"
    - id: "industrial.sap_offer_builder"
      risk_level: "medium"
    - id: "industrial.lnw_generator"
      risk_level: "medium"
    - id: "industrial.cable_calc"
      risk_level: "low"
    - id: "industrial.im_quizmaster"
      risk_level: "low"
```

Audit events:

- `IndustrialSkillExecuted`
- `IndustrialSkillFailed`
- `IndustrialDraftGenerated`
- `NormIndexUpdated`

## Release Requirements

A public B8 release requires:

- all five manifests validate
- all smoke tests pass
- no protected norm content detected
- README documents both install paths
- SECURITY.md documents skill execution risk
- NOTICE.md credits compatible ecosystems
- examples contain no private customer data
- launch plan ready
