# All-Day / All-People Assistant — Gap Analysis

> Honest assessment as of 2026-05-14. "Foundation complete" means the API exists. It does not mean a normal user can use it today.

---

## Section 1: What JARVIS Can Do Today

The following capabilities exist as working code. Caveats reflect the gap between "API exists" and "works reliably for a non-developer."

| Capability | Status | Caveat |
|---|---|---|
| Chat (streaming, multi-model, memory) | Working | Requires API key configuration; no UI model switcher yet for end users |
| Voice dictation (push-to-talk, Whisper, TTS) | Foundation complete | Global hotkey is a skeleton — not a real OS-level hook; Whisper requires manual pip install |
| Document chat (PDF/DOCX/TXT upload, source-linked answers) | Foundation complete | Keyword retrieval only; no vector search; source links exist but citation quality varies |
| Research (browser capture, local history) | Foundation complete | Requires user to manually trigger capture; no full-page extraction; weak source scoring |
| Approval Center (pending actions, medium/high risk gate) | Working | UI exists; requires user to know to navigate there; no badge/notification on new pending items |
| Memory Control Center (view, add, delete, export) | Working | Flat list with no scopes, no source, no "why was this remembered" |
| First-run wizard (setup, provider choice, privacy mode) | Foundation complete | Backend API exists; multi-step frontend wizard UI is not yet built; terminal still needed for setup |
| Computer Use (screenshot, click, type, hotkey) | Foundation complete | pyautogui is an optional dep not installed by default; no per-action confirmation dialog UI |
| MCP Client (JSON-RPC, server registry, .mcp.json) | Foundation complete | HTTP transport only; no stdio transport for local MCP servers; no UI for managing servers |
| Proactive notifications (time triggers, morning briefing) | Foundation complete | APScheduler or asyncio background loop not fully wired; nudges are not quiet-hours-aware |
| Mobile companion (bearer token, PWA shell, chat bridge) | Foundation complete | Chat bridge works over LAN; no QR pairing; no push notifications; HTTP not HTTPS |
| Email (IMAP fetch, SMTP send, digest) | Foundation complete | Plain IMAP/SMTP credentials only; no OAuth; no background polling; digest is on-demand |
| Smart briefing (assembles tasks + email + contacts + proactive) | Foundation complete | Manual trigger only; not wired to Today home page (which does not exist yet) |
| Contact memory (CRUD, follow-ups, who-is) | Foundation complete | Flat JSON store; no deduplication; no import from existing address book |
| Quick capture (auto-classify → task/note/reminder) | Foundation complete | Classification is LLM-based; no background capture agent; no global hotkey integration |
| Focus mode (Pomodoro, DND flag, session log) | Foundation complete | Timer logic exists; DND flag is set but no OS-level DND integration; auto-end on timer is not wired |
| Daily review (end-of-day summary, plan for tomorrow) | Foundation complete | API endpoint exists; not surfaced in UI; no automated end-of-day trigger |
| Skill marketplace (ZIP install, local scan) | Foundation complete | B8 M1 manifest registry complete; no subprocess sandbox; no catalog browsing UI |
| Permission profiles (conservative/normal/power) | Foundation complete | Profiles defined; not surfaced as a user-facing choice in UI |
| Doctor tool (8 health checks, auto-repair) | Working | CLI-invoked; not accessible from main UI without navigating to DiagCenter page |

---

## Section 2: What's Missing for All-Day / All-People Use

### 1. Onboarding — Can a normal user start in 5 minutes without a terminal?

**Current state:** First-run API exists (`/api/first-run/*`). There is no multi-step wizard UI in the frontend. The backend still requires Python environment setup. The Inno Setup installer script exists but CI does not build a `.exe` on Windows runners. No signed binary exists.

**Gap:** A normal Windows user who downloads the repository cannot start JARVIS without opening a terminal, running `pip install`, and starting the FastAPI server manually. The wizard UI is a backend-only foundation.

**Impact:** High. Onboarding is the first impression. If it fails, nothing else matters.

**Source project pattern:** OpenJarvis uses a single pip install + one command start. AnythingLLM ships a self-contained `.exe` with an embedded Node runtime. Both demonstrate that zero-terminal onboarding is achievable.

---

### 2. Daily Command Center — Is there a real "Today" home page?

**Current state:** The default landing page is a chat interface. There is no "Today" view that shows tasks, email count, active focus session, pending approvals and a quick-action bar in one place.

**Gap:** Users open JARVIS and see a chat box. There is no glanceable view of the day. The smart briefing endpoint exists but is not wired to any home page. Pending approvals have no badge. Task count is not visible without navigating.

**Impact:** High. A daily assistant that requires navigation to find daily information is not an all-day assistant.

**Source project pattern:** Khoj shows a "Today" panel with scheduled tasks and reminders on open. AnythingLLM shows workspace status on the home panel.

---

### 3. Memory — Is memory visible, scoped and explainable?

**Current state:** Memory Control Center shows a flat list of entries with view, add, delete and export. Memory entries have no scope, no source, no confidence score and no "why was this remembered" field.

**Gap:** Users cannot tell whether a memory entry came from a conversation, a document, or an agent. There is no workspace-level memory isolation. Session-level vs. persistent memory is not distinguished. Users cannot trust memory they cannot explain.

**Impact:** High. Memory is a trust surface. Unexplainable memory feels surveillance-like and erodes user confidence.

**Source project pattern:** Mem0 uses scopes (user/session/agent/run) with explicit Add/Search/Delete API. Remnic writes readable memory files with source annotations. Letta exposes agent memory with context repositories and identity-bound memory blocks.

---

### 4. Workspaces / Life Areas — Can JARVIS separate Work/Private/Learning?

**Current state:** A workspaces route exists. There is no per-workspace memory scope, no per-workspace document collection, and no per-workspace tool permission set. Switching workspaces does not change what memory or documents are visible.

**Gap:** A user's work questions bleed into personal memory. Documents uploaded for a work project appear in personal document chat. There is no context isolation.

**Impact:** Medium. Critical for users who want to keep work and personal life separated. Becomes high-impact for privacy-sensitive use cases.

**Source project pattern:** AnythingLLM's workspace model gives each workspace its own document collection, chat history and LLM configuration. This is the clearest prior art for workspace isolation.

---

### 5. Proactivity — Can JARVIS remind at the right time without nagging?

**Current state:** ProactiveAgent with time and event triggers exists as a foundation. APScheduler wiring is incomplete. Nudges are not quiet-hours-aware. There is no "max nudges per day per category" limit. Focus mode sets a DND flag but proactive triggers do not check it.

**Gap:** Proactivity either does not fire reliably or fires too often. There is no nudge-rate control. A user in a focus session will receive nudges that break focus.

**Impact:** High. Proactivity done wrong is worse than no proactivity. Nagging destroys trust faster than silence.

**Source project pattern:** Khoj uses scheduling with quiet hours and priority levels. Remnic's open-loops pattern surfaces things that need attention without pushing them.

---

### 6. Voice — Is voice genuinely alltagstauglich (everyday usable)?

**Current state:** Push-to-talk dictation state, browser recording, Whisper transcription path and TTS service exist. The global hotkey is a skeleton script, not a real OS-level keyboard hook. Whisper is an optional dependency that must be pip-installed separately. There is no tray icon to show mic state. Voice status is not visible in the main UI header.

**Gap:** A user who wants to press a hotkey from Excel and speak to JARVIS cannot do so. The hotkey only works when the JARVIS browser window is focused. Whisper transcription requires the user to know it must be installed. TTS response is not toggle-able from the UI.

**Impact:** High. Voice is the headline daily-use feature. If it only works in the browser window, it is not a daily assistant — it is a web app.

**Source project pattern:** isair/jarvis implements offline push-to-talk with Whisper and a real OS hotkey hook. OpenJarvis uses local speech processing with clear status indicators.

---

### 7. Computer Use — Is it safe enough for non-developers?

**Current state:** ComputerAgent with screenshot, click, type, scroll and hotkey tools exists. pyautogui is an optional dependency not installed by default. There is no per-action confirmation dialog that shows a screenshot preview before executing. Computer Use actions appear in the audit log but the user cannot see the log without navigating to it.

**Gap:** A non-developer who enables Computer Use cannot see what JARVIS will do before it does it. There is no pre-action preview dialog. pyautogui is not bundled, so Computer Use silently fails on a clean install.

**Impact:** Medium for current user base (mostly developers). High if the goal is all-people use, because a mistaken click or keystroke on a production document is a trust-destroying event.

**Source project pattern:** Open Interpreter shows a pre-execution confirmation with the planned code. JARVIS's own ConfirmationFlow pattern should be extended to Computer Use at the action level.

---

### 8. Documents / Knowledge — Is doc chat broad and reliable enough?

**Current state:** Local document ingestion for PDF, DOCX and TXT exists. Source-linked answers work. Retrieval is keyword-based. There is no vector search. No chunk-size tuning is exposed. Large documents may have poor recall.

**Gap:** A user with a 200-page PDF manual will get poor retrieval results. There is no way to see which chunks were used in a response. There is no document collection browsing. Web page ingestion requires manual browser capture.

**Impact:** Medium. Document chat works for small documents. For knowledge workers with large document collections it falls short.

**Source project pattern:** AnythingLLM uses vector embeddings per workspace with chunk tuning and source highlighting. Khoj integrates web, GitHub and Notion as knowledge sources beyond local files.

---

### 9. Communication — Are email/calendar drafts safe enough to use?

**Current state:** Email fetch (IMAP) and send (SMTP) exist. Smart briefing can include email digest. There is no email draft agent that composes replies using LLM. There is no calendar integration. Email send is not gated through the Approval Center in the current implementation.

**Gap:** "Draft a reply to the last email from Müller" is not yet possible. Even if it were, there is no Approval Center gate on the send action. Calendar event creation does not exist. OAuth for Gmail/Outlook is not implemented — plain IMAP credentials only.

**Impact:** High. Email drafting is one of the top-requested daily assistant features. An incorrect email send without approval is a serious trust breach.

**Source project pattern:** JARVIS's own Approval Center pattern is the right design — email sends must be medium-risk confirmation actions. No external project to copy; this is JARVIS's own safety model applied to communication.

---

### 10. Mobile Companion — Is mobile more than a chat bridge?

**Current state:** A mobile PWA shell with bearer token auth and a chat bridge exists. The mobile companion works over LAN. There is no QR pairing. There is no Web Push integration. The connection uses HTTP, not HTTPS, which browsers increasingly block for service workers. Approval actions cannot be triggered from mobile.

**Gap:** A user who gets a briefing notification should be able to approve a pending action from their phone. This requires push notifications, HTTPS and a mobile-accessible approval UI. None of these exist.

**Impact:** Medium. Mobile is a companion layer, not the core. But without push and approval, mobile is a passive reader, not a companion.

**Source project pattern:** AnythingLLM's mobile PWA includes offline queue with IndexedDB. Web Push requires a service worker on HTTPS — a documented technical prerequisite.

---

### 11. Tool / MCP Ecosystem — Is tool import safe and observable?

**Current state:** MCP client with JSON-RPC and HTTP transport exists. Server registry in `.mcp.json` is supported. There is no stdio transport for local MCP servers. There is no UI for adding, pinging, enabling or disabling MCP servers. Tool results appear in chat but there is no dedicated tool-output panel.

**Gap:** A non-developer cannot add an MCP server without editing `.mcp.json` directly. There is no risk-level assignment UI for MCP tools. There is no "what can this server do?" preview before enabling.

**Impact:** Medium. MCP is currently a developer feature. For it to be ecosystem-safe, it needs a Trust Center UI.

**Source project pattern:** isair/jarvis uses MCP with explicit server review before enabling. The pattern is: import → review tools → assign trust level → enable.

---

### 12. Skill Marketplace — Is marketplace production-safe?

**Current state:** B8 M1 (manifest registry, Pydantic models, permission-to-RiskLevel mapping, local registry) is complete. B8 M2 (subprocess sandbox, timeout enforcement, filesystem allowlist) is not started. B8 M3 (catalog integration, revocation, rollback) is not started. Skills run in-process without isolation.

**Gap:** Installing a community skill from the marketplace runs that skill's code inside the JARVIS FastAPI process with no sandboxing. This is not production-safe for community-sourced skills.

**Impact:** High. One malicious or broken community skill can crash the entire JARVIS process. This blocks any public marketplace launch.

**Source project pattern:** Open Interpreter runs code in subprocess with confirmation. B8 M2 is the right design; it just needs to be built.

---

### 13. Reliability / Self-Healing — Does JARVIS know when it's broken?

**Current state:** DiagCenter 2.0 with 8 health checks exists. Auto-repair hints are surfaced. DiagCenter is accessible from the UI. However, DiagCenter is not invoked automatically on startup failure. There is no watchdog for backend crash recovery. Background scheduler failures are silent.

**Gap:** If the backend crashes overnight, the next morning's briefing silently fails. There is no "JARVIS is unhealthy" banner in the UI. The tray icon does not reflect backend health. Auto-repair runs only when the user navigates to DiagCenter.

**Impact:** Medium. A daily assistant that silently fails is worse than one that loudly fails — the user does not know they are missing their briefing.

**Source project pattern:** JARVIS's own DiagCenter pattern is the right foundation. It needs to be promoted from a manual tool to an automatic startup check with UI surface.

---

### 14. Product Feel — Does it feel like a daily assistant or a dev tool?

**Current state:** The UI has 13+ pages. The landing page is a chat interface. Navigation requires knowing what the pages are called. There is no tray icon. The app starts in a browser tab. Error messages are technical. There is no dark-mode-first, consumer-grade visual design.

**Gap:** Opening JARVIS feels like opening a developer dashboard. There is no "good morning" greeting, no glanceable status, no warm first impression. The permission profile choice (conservative/normal/power) is not visible during setup. "MCP," "pyautogui," "FastAPI," and "ToolRegistry" should never appear in user-facing text.

**Impact:** High. All-people positioning requires consumer product feel, not developer tool feel. This is not a feature — it is the experience layer that makes all features trustworthy.

**Source project pattern:** AnythingLLM has a clean workspace-first UI with no exposed technical jargon. OpenJarvis uses a minimal chat interface that does not expose internal concepts.

---

## Section 3: Features Deliberately Not Adopted

These patterns from comparison projects were considered and rejected for JARVIS:

| Pattern | Source | Reason Not Adopted |
|---|---|---|
| Always-on microphone ("hey JARVIS" wake word) | General voice assistant pattern | Privacy-first design requires explicit push-to-talk. Always-on mic increases battery use, accidental capture risk and user distrust. JARVIS's mic-off-by-default principle is the correct design. |
| Cloud-required execution | Various SaaS assistants | JARVIS is local-first. Cloud execution for core features violates the privacy promise. Cloud models remain opt-in, never required. |
| AGPL license for the core | Khoj (AGPL) | AGPL requires all network-served modifications to be open-sourced. For a project that wants commercial add-ons and industrial plugins, AGPL creates license complexity. Concepts from Khoj may be studied; no Khoj code is used. |
| Agent-to-agent mesh with external coordination | Letta multi-agent | JARVIS is a single-user local operator. Multi-agent coordination across the network adds attack surface, complexity and latency. Agent roles inside JARVIS (AgentRegistry) are sufficient for the current scope. |
| Auto-send without user review | Various productivity integrations | JARVIS's ConfirmationFlow and Approval Center exist precisely to prevent this. Any integration that bypasses approval — even for "low-risk" sends — is out of scope. |
| Vendor-hosted memory / sync | Supermemory cloud, Mem0 cloud | Memory stays local. Cloud memory sync requires trust in a third-party service that can be subpoenaed, breached or shut down. The local memory.json model is the right default. |
| Norm or legal text in training data / fixtures | Generic AI legal tools | VDE, DIN, DGUV and Beuth texts are copyrighted. B9 stores only metadata and source references. No protected text appears in code, tests or fixtures, regardless of how useful it would be for answer quality. |

---

## Section 4: Priority Matrix

| Feature | User Value | Effort | Risk | Priority |
|---|---|---|---|---|
| First-run wizard frontend (multi-step UI) | High | Medium | Low | P1 |
| Inno Setup CI build on Windows runner (.exe) | High | Medium | Low | P1 |
| Today / Daily Home view (DailyHomePanel.tsx) | High | Medium | Low | P1 |
| Real OS-level global hotkey (pywin32 or keyboard lib) | High | Medium | Medium | P1 |
| Tray icon with mic and health status | High | Low | Low | P1 |
| Memory scopes + source + why fields (Memory Kernel 2.0) | High | Medium | Medium | P1 |
| Email draft agent + Approval Center gate on send | High | High | High | P1 |
| B8 M2 subprocess sandbox for skills | High | High | High | P1 |
| Open Loop Radar (overdue tasks, open follow-ups, nudge limits) | High | Medium | Low | P2 |
| Workspace memory and document isolation | High | High | Medium | P2 |
| Per-action Computer Use confirmation dialog (screenshot preview) | Medium | Medium | Low | P2 |
| MCP Trust Center UI (add server, review tools, assign risk) | Medium | Medium | Medium | P2 |
| Mobile QR pairing + Web Push notifications | Medium | High | Medium | P2 |
| MCP stdio transport (local MCP servers) | Medium | Medium | Low | P2 |
| Calendar event draft (ICS, approval-gated) | Medium | Medium | Medium | P2 |
| Vector search for document retrieval | Medium | High | Low | P3 |
| Email OAuth (Gmail, Outlook) | Medium | High | Medium | P3 |
| Auto-DiagCenter on startup with UI banner | Low | Low | Low | P3 |
| Background proactivity scheduler (quiet hours, DND integration) | High | Medium | Low | P2 |
| Daily review auto-trigger (end of day, plan for tomorrow) | Low | Low | Low | P3 |

---

## Section 5: Recommended Next Implementation Block

The most impactful next block is **B12 All-Day Assistant Hardening**, and the most impactful starting point within that block is **release polish** (B12-M10) followed immediately by the **Daily Home view** (B12-M1). The reasoning is simple: every capability JARVIS has built across B7–B11 is invisible to a normal user who cannot install the software. The installer gap is not a cosmetic problem — it is the distribution gate that blocks all user feedback, all adoption and all validation of whether the foundation work was built correctly. Until a non-technical user can download JARVIS.exe, run it and complete a wizard without opening a terminal, the codebase has no real users and no real feedback loop.

Once the installer unblocks user testing, the Today view is the highest-leverage UI investment because it surfaces the work already done in B11 (briefing, email, contacts, tasks, focus mode) in a way that creates immediate daily value. A user who opens JARVIS and sees their day at a glance — greeting, pending approvals, email count, task list, active focus session — will return the next day. A user who opens a chat box will not. The Today view does not require new backend work; it wires existing endpoints (`/api/briefing/today`, `/api/tasks`, `/api/approvals/pending`, `/api/focus/status`) into a single frontend component. This is the fastest path from "foundation complete" to "daily use."
