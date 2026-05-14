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

**Status:** Foundation complete

Delivered:
- `backend/services/mcp_client.py` — JSON-RPC 2.0 HTTP client (initialize, tools/list, tools/call, ping)
- `backend/services/mcp_registry.py` — Server registry, .mcp.json auto-discovery, RiskLevel inference
- `GET /api/mcp/servers` — list registered MCP servers
- `POST /api/mcp/servers` — add server by name + URL
- `DELETE /api/mcp/servers/{id}` — remove server
- `POST /api/mcp/servers/{id}/refresh` — re-fetch tool list with RiskLevel mapping
- `GET /api/mcp/servers/{id}/ping` — connectivity check
- `GET /api/mcp/tools` — all tools from all online servers
- `POST /api/mcp/tools/call` — call a tool (server_id + tool_name + arguments)
- `POST /api/mcp/sync` — sync from .mcp.json
- `.mcp.json` example config at project root
- `McpServerCard.tsx` frontend component

Remaining:
- [ ] MCP server config UI page
- [ ] Stdio transport (for local MCP servers)
- [ ] Tool results shown in chat
- [ ] MCP tools integrated into ToolRegistry auto-discovery on startup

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

**Status:** Foundation complete

Delivered:
- `backend/services/doctor.py` — 8 health checks (Python, Node, frontend dist, data/log dirs, .env, Ollama, Ollama model)
- `GET /api/doctor/check` — full system check with fix suggestions
- `POST /api/doctor/repair/dirs` — auto-create missing directories
- `POST /api/doctor/repair/env` — copy .env.example → .env
- `POST /api/doctor/repair/all` — run all auto-repairs + re-check
- `backend/services/first_run.py` — wizard state (5 steps: welcome, provider, check, privacy, done)
- `GET /api/wizard/status` — current wizard state
- `GET /api/wizard/onboarding` — combined wizard + system-check status
- `POST /api/wizard/advance` — advance to next step
- `POST /api/wizard/reset` — restart wizard
- `installer/JARVIS.iss` — Inno Setup 6 spec for single .exe build
- `DoctorPanel.tsx` — frontend health check UI with auto-repair button

Remaining:
- [ ] Real Inno Setup .exe build in CI (requires Inno Setup on Windows runner)
- [ ] First-run wizard UI page (multi-step frontend flow)
- [ ] Auto-update trigger from UI (update_center.py already handles GitHub releases)
- [ ] Tray icon integration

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
