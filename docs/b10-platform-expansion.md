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

**Status:** Foundation complete

Delivered:
- `backend/services/computer_use.py` — pyautogui wrapper (screenshot, click, type, scroll, hotkey, move; FAILSAFE=True)
- `backend/routes/computer_use.py` — REST endpoints at `/api/computer/*`
- `GET /api/computer/status` — availability check + install hint
- `GET /api/computer/screenshot` — full-screen capture → base64 PNG (risk: low)
- `POST /api/computer/click` — click at x/y (risk: medium)
- `POST /api/computer/type` — type text at focus (risk: medium, max 1000 chars)
- `POST /api/computer/scroll` — scroll at x/y (risk: medium)
- `POST /api/computer/hotkey` — key combo e.g. ["ctrl","c"] (risk: high)
- `POST /api/computer/move` — move mouse (risk: low)
- `ComputerUsePanel.tsx` — frontend panel with screenshot preview, type and hotkey inputs

Remaining:
- [ ] WindowsAllowlist (only allow actions on specific window titles)
- [ ] Per-action ConfirmationFlow (medium/high risk must go through approval UI)
- [ ] pyautogui in optional deps (add to pyproject.toml `[computer]` extra)
- [ ] ComputerAgent that plans multi-step sequences

## B10.5 — Visible Permission Model

See above (Wave 1).

## B10.6 — Proactivity

**Status:** Foundation complete

Delivered:
- `backend/services/proactive_agent.py` — trigger store, notification queue, time-trigger evaluation
- `backend/routes/proactive.py` — CRUD for triggers, fire, evaluate, dismiss notifications, status
- `GET /api/proactive/triggers` — list all triggers
- `POST /api/proactive/triggers` — add trigger (time | event | threshold)
- `DELETE /api/proactive/triggers/{id}` — remove trigger
- `POST /api/proactive/triggers/{id}/fire` — manual fire
- `GET /api/proactive/notifications` — pending notifications
- `POST /api/proactive/notifications/{id}/dismiss` — dismiss
- `GET /api/proactive/status` — active trigger count + recent notifications
- `POST /api/proactive/evaluate` — evaluate all time/threshold triggers now
- Default trigger: Morgen-Briefing at 08:00
- `ProactiveNotification.tsx` — fixed bottom-right toast panel, auto-polls every 60 s

Remaining:
- [ ] Background scheduler (APScheduler or asyncio loop) for automatic evaluation
- [ ] Event triggers (react to backend events like agent errors, task completion)
- [ ] Threshold triggers (e.g. disk usage, error count)
- [ ] Trigger config UI page

## B10.7 — Mobile Companion

**Status:** Foundation complete

Delivered:
- `backend/services/mobile_auth.py` — SHA-256 bearer token store, 30-day TTL, generate/validate/revoke/list
- `backend/routes/mobile.py` — token CRUD + authenticated endpoints
- `POST /api/mobile/tokens` — generate bearer token (raw shown once)
- `GET /api/mobile/tokens` — list active tokens (hashes hidden)
- `DELETE /api/mobile/tokens/{id}` — revoke token
- `GET /api/mobile/status` — authenticated ping
- `GET /api/mobile/briefing` — today's proactive notifications for mobile
- `POST /api/mobile/chat` — chat bridge to general agent
- `frontend/public/mobile.html` — standalone PWA shell (token login + chat, no build step)

Remaining:
- [ ] Offline queue (IndexedDB on client, sync on reconnect)
- [ ] Push notifications (Web Push / FCM)
- [ ] QR code pairing flow (show QR with IP + token)
- [ ] HTTPS / mkcert setup for LAN access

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

**Status:** Foundation complete

Delivered:
- `backend/services/skill_marketplace.py` — local skill scan, ZIP install/uninstall, GitHub registry fetch with cache
- `backend/routes/marketplace.py` — REST endpoints at `/api/marketplace/*`
- `GET /api/marketplace/skills` — list all installed skills from `jarvis_skills/`
- `GET /api/marketplace/skills/{id}` — skill detail
- `GET /api/marketplace/registry` — fetch remote index (cached in `data/marketplace_cache.json`)
- `POST /api/marketplace/install/zip` — install from uploaded ZIP (max 10 MB, expects `skill.json` in root)
- `DELETE /api/marketplace/skills/{id}` — uninstall
- `SkillMarketplace.tsx` — frontend panel with ZIP upload, list, risk badges, uninstall

Remaining:
- [ ] Subprocess sandbox (run skill tools in isolated process)
- [ ] Drag-and-drop ZIP in UI
- [ ] One-click install from registry (download + install flow)
- [ ] Skill update check (compare installed vs. registry version)

## B10.10 — Marketing Foundation

**Status:** Foundation complete

Delivered:
- `frontend/public/landing.html` — dark-themed landing page: hero, stats bar, 9-card features grid, comparison table (JARVIS vs. ChatGPT Desktop vs. Copilot), 3-step install guide, footer
- Serves at `/landing.html` via existing static file mount, no build step

Remaining:
- [ ] Demo video / GIF
- [ ] Community channels (Discord / Reddit)
- [ ] Show HN post draft
- [ ] og:image / social preview card

---

## B12 — All-Day Assistant Hardening

### B12 M1 — Persistent User Profile (User Scope Memory)

**Status:** Foundation complete

Delivered:
- `backend/services/user_profile.py` — SQLite-backed key-value user profile (table `user_profile`), `get_all()`, `get()`, `set()`, `set_many()`, `delete()`, `reset()`, `as_context_string()`
- `backend/routes/user_profile.py` — REST API at `/api/profile`
- `GET /api/profile` — read full profile
- `PATCH /api/profile` — update one or more fields (name, language, timezone, work_start, work_end, any custom key)
- `DELETE /api/profile/{key}` — delete one key
- `DELETE /api/profile` — reset entire profile
- `GET /api/profile/context` — preview the context string that gets injected into every chat
- `context_assembly.py` — user profile is now injected as first system_hint in every chat context bundle

Well-known profile keys: `name`, `display_name`, `language`, `timezone`, `work_start`, `work_end`

Remaining:
- [ ] Profile setup step in First-Run Wizard UI
- [ ] Profile editor component in Settings page
- [ ] Vector embeddings for semantic fact search (upgrade from keyword search)
- [ ] Memory decay / TTL for low-importance facts
