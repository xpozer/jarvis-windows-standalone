# NOTICE.md

# Notices and Acknowledgments

JARVIS Windows Standalone is distributed under the MIT License unless otherwise stated.

Copyright:

```text
Copyright (c) 2026 Julien Negro
```

## agentskills.io

JARVIS B7 SkillCompat is designed for interface compatibility with the agentskills.io open skill standard.

No agentskills.io implementation code is included unless explicitly stated in a future file-level notice. Compatibility means that JARVIS can parse, validate and execute compatible manifests through its own runtime, security model and audit system.

## OpenJarvis

OpenJarvis is acknowledged as an important ecosystem inspiration for local-first AI agents and community skill distribution.

Project: https://github.com/open-jarvis/OpenJarvis
License: Apache 2.0

JARVIS does not copy OpenJarvis source code. B7 and B8 are based on interface compatibility and independent implementation. The goal is ecosystem interoperability, not code reuse.

## Hermes Agent

Hermes Agent is referenced as a compatible skill source for agentskills.io-style skill catalogs.

No Hermes Agent skill code is included in this repository by default. Users may install compatible external skills only under their respective licenses.

License: follow the license of the specific Hermes Agent repository or skill package used by the user.

## OpenClaw

OpenClaw is referenced as a compatible community skill source.

No OpenClaw skill code is included in this repository by default. Users may install compatible external skills only under their respective licenses.

License: follow the license of the specific OpenClaw repository or skill package used by the user.

## Whisper

Whisper and compatible STT implementations may be used for speech-to-text functionality depending on the installation mode and configured dependencies.

Project: https://github.com/openai/whisper
License: MIT

## Piper TTS

Piper TTS may be used for local text-to-speech output.

Project: https://github.com/rhasspy/piper
License: MIT

## FastAPI

JARVIS uses FastAPI for backend APIs.

Project: https://github.com/fastapi/fastapi
License: MIT

## Pydantic

JARVIS uses Pydantic for data validation and schema modeling.

Project: https://github.com/pydantic/pydantic
License: MIT

## Industrial content

Industrial modules such as VDE Lookup, SAP Offer Builder, Leistungsnachweis Generator, Cable Calc and IM Quizmaster are workflow helpers.

They must not include protected standard texts from VDE, DIN, DGUV or other copyrighted technical standards.

Allowed content:

- structural references
- workflow scaffolding
- user-provided notes
- public metadata
- generated explanations that do not reproduce protected norm text
- source references to official publishers

## No protected standard text

JARVIS and the planned `jarvis-industrial-de` plugin must not include protected VDE, DIN, Beuth or paid standard text in source code, tests, examples or generated fixtures.

Allowed content is limited to metadata, identifiers, source references, user-created summaries and links to official publishers.

## License review rule

Any future third-party code reuse requires explicit license review before inclusion.

## Trademark and naming note

All third-party project names, product names and organization names remain the property of their respective owners. Mentioning them does not imply endorsement, sponsorship or affiliation.
