# Ecosystem References

This document lists external projects that inform the JARVIS roadmap. The goal is not blind copying. The goal is to learn from proven product patterns, rebuild what fits JARVIS as a clean-room implementation, and preserve license compliance.

## Rule

JARVIS may adopt ideas, workflows and interface patterns from other open-source projects. Code reuse is allowed only after license review and must preserve notices, attribution and compatibility with the MIT distribution model.

Default strategy:

1. Study public behavior and documentation.
2. Rebuild the feature in JARVIS architecture.
3. Preserve AgentRegistry, ToolRegistry, RiskLevels, ConfirmationFlow, AuditLog, DiagCenter and WindowsAllowlist.
4. Add attribution when an external project materially inspired the feature.
5. Do not copy code from projects with unclear or incompatible license terms.

## OpenJarvis

Links:

- Repository: https://github.com/open-jarvis/OpenJarvis
- Project site: https://open-jarvis.github.io/OpenJarvis/
- License: Apache 2.0

Useful ideas for JARVIS:

- local-first personal AI positioning
- composable on-device agent stack
- installer simplicity and developer onboarding
- evaluation mindset for latency, cost, energy and accuracy
- ecosystem-first roadmap

JARVIS adoption plan:

- Rebuild compatible concepts around the existing Windows-native JARVIS runtime.
- Do not copy OpenJarvis code unless a dedicated PR performs an Apache 2.0 license review and NOTICE update.
- Use OpenJarvis as an ecosystem compatibility target for B8 and B9.

## isair/jarvis

Links:

- Repository: https://github.com/isair/jarvis

Useful ideas for JARVIS:

- private local voice assistant positioning
- conversational always-present assistant experience
- offline dictation as a mass-user feature
- memory with privacy controls
- MCP/tool ecosystem thinking
- Chrome and screen interaction patterns

JARVIS adoption plan:

- Rebuild dictation and privacy patterns independently.
- Do not copy code unless the license is explicitly reviewed and confirmed compatible.
- Prioritize B7 Dictate Anywhere because it is one of the clearest mass-user value propositions.

## Open Interpreter

Links:

- Repository: https://github.com/openinterpreter/open-interpreter

Useful ideas for JARVIS:

- natural-language interface to the computer
- code and shell execution with approval
- browser control for research
- local model provider flexibility
- explicit warning around auto-run behavior

JARVIS adoption plan:

- Rebuild safe action execution through JARVIS ToolRegistry and ConfirmationFlow.
- Avoid raw shell execution as a default feature.
- Use Open Interpreter as a reference for what users expect from computer-control agents, but keep JARVIS safer by default.

## AnythingLLM

Links:

- Product site: https://anythingllm.com/
- Repository: https://github.com/Mintplex-Labs/anything-llm

Useful ideas for JARVIS:

- one-click desktop value proposition
- local document chat for normal users
- workspace-based organization
- local by default privacy messaging
- broad document support
- no-account-needed positioning

JARVIS adoption plan:

- Rebuild document ingestion and workspace chat around JARVIS local storage and WindowsAllowlist.
- Prioritize PDFs, DOCX, TXT, Markdown, CSV and XLSX in B7.
- Keep source references visible in every document answer.

## What JARVIS should copy as product patterns

Copy as product pattern, not code:

- OpenJarvis: local-first personal AI framing and simple onboarding.
- isair/jarvis: offline dictation and privacy-first voice assistant pitch.
- Open Interpreter: natural-language computer control with confirmation.
- AnythingLLM: document chat, workspaces and one-click local desktop UX.

## What JARVIS should not copy

Do not copy:

- code without license review
- protected assets
- branding or names that imply affiliation
- unsafe auto-run patterns
- cloud-first assumptions
- always-on microphone defaults
- uncontrolled shell execution

## JARVIS differentiation

JARVIS should combine the best mass-user ideas with a stricter safety architecture:

- Read / Draft / Execute model
- ConfirmationFlow before side effects
- AuditLog for every relevant action
- DiagCenter for self-healing and fix hints
- WindowsAllowlist for file boundaries
- local-first default
- visible memory controls
