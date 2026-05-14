# B10 Platform Expansion

Full specification for B10 subtracks.

## Recommended Order

1. B10.5 Visible Permission Model ← Wave 1 (done)
2. B10.1 Multi-Provider Brain + B10.2 Local Models (parallel) ← Wave 1 (done)
3. B10.3 MCP as Standard Tool Layer
4. B10.8 Onboarding and Installer
5. B10.6 Proactivity
6. B10.7 Mobile Companion
7. B10.4 Computer Use
8. B10.9 Skill Marketplace
9. B10.10 Marketing Foundation

## B10.5 — Visible Permission Model (Wave 1)

**Status:** Foundation complete

Delivered:
- `GET /api/permissions/profile` — active profile + available profiles
- `POST /api/permissions/profile` — switch profile (conservative / normal / power)
- `GET /api/permissions/history` — last N permission decisions
- `POST /api/agents/emergency-stop` — kill all active agents
- `RiskBadge` component (frontend)
- `EmergencyStop` component (frontend)

Remaining:
- [ ] Permission history UI page
- [ ] Profile switcher UI in settings
- [ ] RiskBadge integrated into Approval Center cards
- [ ] EmergencyStop in main toolbar

## B10.1 — Multi-Provider Brain (Wave 1)

**Status:** Foundation complete

Delivered:
- `GET /api/providers/health` — active provider, ollama status, openrouter key present
- `GET /api/providers/models` — list available models from Ollama + OpenRouter
- Per-agent model override ready via llm_router.py `chat(provider=...)` param

Remaining:
- [ ] Encrypted API key storage (keyring integration)
- [ ] Per-agent model config UI
- [ ] Provider switching UI

## B10.2 — Local Models as Default (Wave 1)

**Status:** Foundation complete

Delivered:
- `GET /api/providers/models` — Ollama model list with size_gb
- `POST /api/providers/privacy-mode` — enable/disable Privacy Mode
- `GET /api/providers/hardware-check` — RAM check, Ollama reachability, CPU count

Remaining:
- [ ] Onboarding model picker UI
- [ ] Privacy Mode indicator in header
- [ ] Local embeddings (sentence-transformers or Ollama embed)

## B10.3 — MCP as Standard Tool Layer

**Status:** Not started

Scope:
- MCP client in ToolRegistry
- MCP server config UI
- Auto-discovery via .mcp.json
- RiskLevel mapping for MCP tools

## B10.4 — Computer Use

**Status:** Not started

Scope:
- ComputerAgent with screenshot, click, type, scroll, hotkey
- Permission prompts for every action
- WindowsAllowlist for target windows

## B10.5 — Visible Permission Model

See above (Wave 1).

## B10.6 — Proactivity

**Status:** Not started

Scope:
- ProactiveAgent with time/event/threshold triggers
- Morning briefings and nudges
- User-configurable triggers

## B10.7 — Mobile Companion

**Status:** Not started

Scope:
- Token-auth API bridge
- Mobile PWA
- Offline queue
- Push notifications

## B10.8 — Onboarding and Installer

**Status:** Not started

Scope:
- Single `.exe` installer
- First-run wizard
- Auto-update
- Doctor Tool (replaces script sprawl)

## B10.9 — Skill Marketplace

**Status:** Not started (depends on B8 SkillCompat)

Scope:
- Skill format (B8 manifest)
- Drag-and-drop ZIP loader
- GitHub registry source
- Browser UI
- Subprocess sandbox

## B10.10 — Marketing Foundation

**Status:** Not started

Scope:
- Landing page
- Demo video
- Comparison table
- Community channels
- Show HN post
