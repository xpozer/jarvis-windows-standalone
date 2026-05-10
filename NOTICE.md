# Notice

JARVIS Windows Standalone is released under the MIT License.

Copyright:

```text
Copyright (c) 2026 Julien Negro
```

## Interface compatibility

JARVIS may implement compatibility layers for public skill interface formats, including agentskills.io style manifests and related skill metadata structures.

This repository does not claim ownership of the agentskills.io standard. The goal is interoperability through independently implemented interface compatibility.

## OpenJarvis inspiration

The planned `jarvis-industrial-de` package is intended to be usable as an OpenJarvis compatible skill pack and as a native JARVIS plugin.

OpenJarvis is acknowledged as an ecosystem inspiration for plugin distribution and community reach.

No OpenJarvis source code is copied into this repository as part of this compatibility work.

## External ecosystems

Future import adapters may support public skill formats inspired by or used in ecosystems such as Hermes Agent and OpenClaw.

Those adapters are planned as format translators and manifest readers. They must not copy protected third party code.

## Industrial content

Industrial modules such as VDE Lookup, SAP Offer Builder, Leistungsnachweis Generator, Cable Calc and IM Quizmaster are workflow helpers.

They must not include protected standard texts from VDE, DIN, DGUV or other copyrighted technical standards.

Allowed content:

- structural references
- workflow scaffolding
- user provided notes
- public metadata
- generated explanations that do not reproduce protected norm text

## License review rule

Any future third party code reuse requires explicit license review before inclusion.
