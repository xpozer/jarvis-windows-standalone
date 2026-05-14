# B10 Platform Expansion: From Tool to Platform

## Goal

Make JARVIS usable for everyone while staying Windows-only for now. Backend, frontend and installer are opened toward the private user market.

B10 is intentionally placed after the current B7 Everyday Operator, B8 SkillCompat and B9 IndustrialPlugin roadmap. The original idea was drafted as another B7 expansion, but strategically it belongs behind the existing roadmap as a broader platform expansion.

## Guiding Idea

JARVIS already has a strong core:

- AgentRegistry
- ToolRegistry with RiskLevels
- AuditLog
- DiagCenter
- Dashboard

What is still missing is the outward opening:

- freely selectable models
- tools through MCP
- onboarding without technical knowledge
- visible security
- proactivity
- mobile companion

B10 turns the internal tool into a consumer-facing platform.

---

## B10.1 Multi-Provider Brain

One brain is no longer enough. PyGPT, Jan and LM Studio win users with free model choice.

### Tasks

- ProviderAdapter interface: `chat`, `stream`, `embed`, `vision`, `tools`
- Adapters for OpenAI, Anthropic, Google, xAI, DeepSeek and Mistral
- Adapters for Ollama and LM Studio as local providers
- ModelRouter with rules for cost, latency, privacy and task type
- Per-agent model configuration
- API keys encrypted in SecurityAgent
- Fallback chain when a provider is down

### Deliverable

```text
backend/providers/
```

Minimum scope:

- at least five provider adapters
- router tests
- settings page in the dashboard

---

## B10.2 Local Models as Default

Privacy is the strongest selling point for the private user market. Without offline mode, JARVIS is not the first choice for many users.

### Tasks

- Ollama integration with auto-detection
- model picker in onboarding
- recommended models: Mistral 7B, Llama 3 8B, Phi-3
- hardware check for RAM, VRAM and CPU
- model recommendation based on hardware
- local embedding model through Ollama
- integrate local Whisper STT fully into onboarding and dictation
- Privacy Mode switch that blocks all cloud providers

### Deliverable

Onboarding asks for Privacy Mode and automates Ollama setup as far as possible.

---

## B10.3 MCP as Standard Tool Layer

Building every tool manually does not scale. MCP is the emerging standard tool layer. Every MCP server in the ecosystem should be attachable.

### Tasks

- MCP client inside ToolRegistry in addition to JARVIS' own MCP server
- config UI to add, test and activate MCP servers
- auto-discovery for local MCP servers
- bundled preconfigured server profiles: Filesystem, Git, Browser, Memory
- automatic or manual RiskLevel mapping per MCP tool

### Deliverable

A user can add an MCP server by URL or command in the dashboard and use it immediately.

---

## B10.4 Computer Use

PyGPT and OpenClaw show where the market is going. The agent controls mouse and keyboard and understands the screen.

### Tasks

- ComputerAgent with tools: screenshot, click, type, scroll, hotkey
- vision model for screen understanding through Claude, GPT with Vision or local-capable alternatives
- safety layer: every action is treated as a high-risk action and requires permission prompt
- recording mode for repeatable workflows
- sandbox option through separate desktop or VM

### Deliverable

Demo tasks:

- open Outlook and draft an email to a contact
- scroll a PDF and summarize visible sections
- navigate a website and extract relevant information

---

## B10.5 Visible Permission Model

RiskLevels already exist internally. End users need to see and control them.

### Tasks

- permission prompt component in dashboard: Allow, Deny, Always allow, Never
- RiskBadge with color code per tool action
- permission history in AuditLog viewer
- default profiles: Careful, Normal, Power User
- emergency stop button always visible

### Deliverable

Every tool execution above low risk creates a visible prompt with a clear explanation of what will happen.

---

## B10.6 Proactivity

Vellum, Leon 2.0 and Hermes have proactivity engines. A purely reactive assistant feels outdated.

### Tasks

- ProactiveAgent as its own agent
- triggers: time, event and threshold
- event examples: new mail, calendar entry
- threshold examples: battery, disk space
- morning briefing, evening briefing and pre-meeting briefing
- nudges for open tasks through Telegram and desktop notification
- learning curve: suggestions that are rejected become less frequent

### Deliverable

Example morning briefing with calendar, weather, mail and tasks.

---

## B10.7 Mobile Companion

The Telegram bot is useful but not enough. JARVIS needs a full mobile companion through a secure bridge.

### Tasks

- REST and WebSocket API with token auth
- Mobile PWA frontend with voice input, push and quick actions
- tunneling through Cloudflare or self-hosted reverse proxy
- offline queue for commands while backend is unavailable
- push notifications for proactive alerts

### Deliverable

PWA installable on iOS and Android with the same core function set as desktop chat.

---

## B10.8 Onboarding and Installer

Thirty or more batch scripts in the repo root scare non-technical users. The product needs one installer and one start path.

### Tasks

- single executable installer through Inno Setup or NSIS
- wizard: language, model selection, local/cloud mode, API keys, permission profile, optional Telegram
- auto-update through GitHub Releases
- Doctor Tool replacing the script sprawl with menus: Self Check, Diagnose, Repair, Update
- first-steps tour in dashboard

### Deliverable

One `.exe`, one double click, five wizard steps, running application.

---

## B10.9 Skill Marketplace

PyGPT, Open WebUI and AnythingLLM grow through community extensions. Without a marketplace, JARVIS stays too dependent on one maintainer.

### Tasks

- define skill format: manifest, code, permissions, risk defaults
- local skill loader with drag-and-drop ZIP
- online registry using a GitHub repository as the first source
- skill browser in dashboard with search, rating and install
- sandbox for skill execution

### Deliverable

At least five example skills:

- Weather
- Notes
- Pomodoro
- File Search
- Website Summary

---

## B10.10 Marketing Foundation

Promotion means visibility. Today the project is too hard to find and too hard to understand at first glance.

### Tasks

- landing page through GitHub Pages with screencast, feature list and download button
- 90-second demo video without voiceover if necessary
- comparison table against Jan, PyGPT and OpenClaw
- README with a clear pitch in the first three lines
- posting plan: r/LocalLLaMA, r/selfhosted, Hacker News Show HN, Product Hunt
- Discord or GitHub Discussions for community
- listings on OpenAlternative, AlternativeTo and Slashdot

### Deliverable

Launch-ready package that can be sent out on launch day.

---

## Order and Dependencies

```text
B10.1 Multi-Provider ──┐
                       ├──> B10.4 Computer Use
B10.2 Local Models ────┘
B10.3 MCP ─────────────────> B10.9 Skill Marketplace
B10.5 Permissions ──> prerequisite for B10.4, B10.6, B10.9
B10.6 Proactivity ─> uses B10.7 Mobile for push
B10.7 Mobile ──┐
B10.8 Installer├─> B10.10 Marketing
B10.9 Skills ──┘
```

Recommended implementation order:

1. B10.5 Permissions foundation
2. B10.1 Multi-Provider and B10.2 Local Models in parallel
3. B10.3 MCP Client
4. B10.8 Installer and Onboarding
5. B10.6 Proactivity
6. B10.7 Mobile PWA
7. B10.4 Computer Use
8. B10.9 Skill Marketplace
9. B10.10 Marketing Launch

---

## Boundaries

B10 does not include:

- Mac support
- Linux support
- own LLM training
- voice cloning
- multi-user administration

JARVIS stays single-user and Windows-only for this block.

---

## Definition of Done for B10

B10 is done when:

- a non-technical user installs JARVIS through one installer
- the user chooses Privacy Mode in the wizard
- the user has a working assistant with an Ollama model after five minutes
- calendar integration and Telegram or Mobile bridge are available
- a power user can enable cloud model, MCP server, Computer Use and a marketplace skill in the same installation
- landing page is live
- demo video is online
- Show HN post is prepared
