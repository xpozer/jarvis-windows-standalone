# COMPARISON.md

# JARVIS Comparison Matrix

This comparison is intended for roadmap and positioning work. It should be reviewed periodically because external projects evolve quickly.

Assumption: the table compares product direction and documented public capabilities, not every internal implementation detail.

| Feature | JARVIS | OpenJarvis | isair/jarvis | Microsoft JARVIS | Sources |
|---|---|---|---|---|---|
| Primary positioning | Local-first Windows everyday operator with industrial-grade safety | Local-first personal AI / agent framework | Private local voice assistant | Research system connecting LLMs and ML models | JARVIS repo, OpenJarvis repo, isair/jarvis repo, Microsoft JARVIS paper/repo |
| Mass-user Windows onboarding | B7 top priority | Not the main positioning | Partial / project dependent | No | Project docs |
| Windows-native | Yes | Partial / WSL or environment dependent | Limited / platform dependent | Not productized as Windows assistant | Project docs |
| Linux | Not primary | Yes | Yes / project dependent | Research code | Project docs |
| macOS | Not primary | Yes | Stronger fit in many flows | Research code | Project docs |
| Local LLM | Yes | Yes | Yes | Research-oriented | Project docs |
| Cloud LLM | Optional | Optional | Optional | Research-oriented | Project docs |
| Voice input | Yes, mic default off | Possible / ecosystem dependent | Strong focus | Not the core product | Project docs |
| Voice output | Piper / TTS planned and supported | Possible / ecosystem dependent | Strong focus | Not the core product | Project docs |
| Dictation anywhere | B7 priority | Not primary differentiator | Strong feature direction | No | Project docs |
| Local document chat | B7 priority | Possible through ecosystem | Possible through tools | Not productized for users | Project docs |
| Browser research with sources | B7 priority | Agent/browser capability possible | Tool dependent | Research orchestration | Project docs |
| Multi-agent architecture | Yes, AgentRegistry | Yes, agent framework | Assistant/tool model | Yes, research orchestration | Project docs |
| Tool registry | Yes | Yes / framework dependent | MCP/tools | Research tools | Project docs |
| RiskLevels | First-class | Different model | Different model | No product RiskLevel UX | Project docs |
| ConfirmationFlow | First-class | Varies by agent | Tool control varies | Research-oriented | Project docs |
| AuditLog | First-class | Traces/evals focus | Privacy/redaction focus | Research logs | Project docs |
| Self-healing diagnostics | DiagCenter 2.0 | Doctor-style checks | Local diagnostics vary | No Windows product layer | Project docs |
| WindowsAllowlist | First-class | No dedicated equivalent | No dedicated equivalent | No | Project docs |
| Skill compatibility | B8 planned | Native ecosystem | MCP/tool ecosystem | No agentskills.io focus | Project docs |
| Plugin system | B8/B9 planned | Yes | MCP/tools | Research modules | Project docs |
| MCP | Possible future bridge | Ecosystem dependent | Yes / strong direction | No product focus | Project docs |
| Enterprise-ready | Not yet, safety model foundation exists | Research/developer oriented | Personal assistant oriented | Research oriented | Project docs |
| GDPR documented | Planned through local-first/security docs | Not JARVIS-specific | Privacy-focused but different documentation | No product documentation | Project docs |
| German everyday UX | Planned | No | No | No | Project docs |
| German industry focus | B9 planned | No | No | No | JARVIS roadmap |
| Open source | Yes | Yes | Yes | Yes | Licenses |
| License | MIT | Apache 2.0 | Repository license applies | MIT | Repositories |

## Strategic Reading

OpenJarvis is stronger as an ecosystem and research-driven framework.

isair/jarvis is strong in private local voice and dictation positioning.

Microsoft JARVIS is historically important as a research concept, not as a mass-user Windows assistant.

JARVIS should not try to win by being the biggest framework. The clearest market position is:

> A local-first Windows AI operator for everyday PC work, with industrial-grade safety controls.

## Roadmap Implication

The priority order should remain:

1. B7 Everyday Operator
2. B8 SkillCompat
3. B9 IndustrialPlugin

This keeps the project understandable for normal users while preserving specialist credibility and future ecosystem growth.
