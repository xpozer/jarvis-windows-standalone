# B7 Everyday Operator Architecture

B7 is the mass-adoption layer for JARVIS. It moves the product from an industrial-first assistant toward a local-first Windows AI operator for normal users.

The goal is simple: a non-developer should install JARVIS, speak to the PC, dictate into any app, understand local documents, research with sources, draft text and approve safe actions without learning Python, Node, Ollama, ports or developer tooling.

## Product Positioning

JARVIS becomes:

> A local-first Windows AI operator that helps you talk to your PC, dictate anywhere, understand your documents, research with sources, automate safe actions and keep your data private.

Industrial-grade safety remains the differentiator:

- AgentRegistry
- ToolRegistry with RiskLevels
- ConfirmationFlow
- AuditLog
- DiagCenter 2.0
- WindowsAllowlist

## User-Facing Pillars

| Pillar | User wording | Technical system |
|---|---|---|
| Dictate Anywhere | Press a hotkey, speak, text appears in the active app | Push-to-talk, STT pipeline, active app insertion, clipboard fallback |
| Local Documents | Drop files or folders and ask questions | Local ingestion, chunking, embeddings/index, source citations |
| Research with Sources | Research a topic and show where it came from | Browser/research tool, source extraction, citation output |
| Safe Actions | JARVIS asks before changing anything | RiskLevels, ConfirmationFlow, Approval Center |
| Personal Memory | Save only what you choose and edit/delete it anytime | Memory store, viewer, edit/delete/forget APIs |
| Friendly Diagnostics | Tell me what is broken and how to fix it | DiagCenter 2.0, plain-language fix mapping |

## Everyday Operator Module Diagram

```mermaid
flowchart TB
    User((Windows User))

    subgraph Onboarding[First Run Onboarding]
        Setup[Setup Wizard]
        Provider[Provider Selection]
        MicTest[Microphone Test]
        Privacy[Privacy Summary]
        FolderPick[Workspace Folder Picker]
    end

    subgraph EverydayUI[Everyday Dashboard]
        DictateCard[Dictate Anywhere]
        DocsCard[Local Documents]
        ResearchCard[Research]
        DraftCard[Draft Writer]
        TaskCard[Tasks]
        ApprovalCard[Approval Center]
        MemoryCard[Memory Control]
    end

    subgraph Core[Existing JARVIS Core]
        AgentRegistry[AgentRegistry]
        ToolRegistry[ToolRegistry + RiskLevels]
        Confirmation[ConfirmationFlow]
        Audit[(AuditLog)]
        Diag[DiagCenter 2.0]
        Allowlist[WindowsAllowlist]
    end

    subgraph Services[Everyday Services]
        Dictation[Dictation Service]
        Ingestion[Document Ingestion]
        LocalChat[Document Chat]
        Research[Research Service]
        Drafts[Draft Writer]
        Tasks[Task Planner]
        Memory[Memory Manager]
    end

    User --> Setup
    Setup --> Provider --> MicTest --> Privacy --> FolderPick
    FolderPick --> EverydayUI
    EverydayUI --> Dictation & Ingestion & LocalChat & Research & Drafts & Tasks & Memory
    Dictation --> ToolRegistry
    Ingestion --> Allowlist
    LocalChat --> AgentRegistry
    Research --> ToolRegistry
    Drafts --> ToolRegistry
    Tasks --> ToolRegistry
    Memory --> Audit
    ToolRegistry --> Confirmation
    Confirmation --> Audit
    ToolRegistry --> Diag
```

## Core UX Rule: Read, Draft, Execute

JARVIS must avoid technical wording in the mass-user UI.

| Internal model | User wording | Behavior |
|---|---|---|
| low risk | Read | JARVIS can read or analyze local allowed content |
| medium risk | Draft | JARVIS can prepare text or a file, but asks before applying |
| high risk | Execute | JARVIS needs explicit approval before changing apps, files or sending anything |

This becomes the main trust model for normal users.

## First-Run Sequence

```mermaid
sequenceDiagram
    participant User
    participant UI as First Run UI
    participant Backend
    participant Diag as DiagCenter
    participant Provider as Provider Check
    participant Voice as Voice Check
    participant Workspace as Workspace Setup
    participant Audit as AuditLog

    User->>UI: Start JARVIS first time
    UI->>Backend: GET /first-run/status
    Backend-->>UI: setup required
    UI->>Provider: choose local / cloud / hybrid
    Provider-->>UI: provider status and plain explanation
    UI->>Voice: test microphone and push-to-talk
    Voice-->>UI: audio device ok / fix hint
    UI->>Workspace: choose local document folder
    Workspace->>Backend: validate WindowsAllowlist scope
    Backend->>Diag: run beginner readiness check
    Diag-->>UI: plain-language readiness result
    Backend->>Audit: FirstRunCompleted
    UI-->>User: Everyday dashboard ready
```

## Dictate Anywhere Flow

```mermaid
sequenceDiagram
    participant User
    participant Hotkey
    participant Voice as Dictation Service
    participant STT
    participant Editor as Correction UI
    participant Tool as Active App Insert Tool
    participant Confirmation
    participant Audit

    User->>Hotkey: Press push-to-talk
    Hotkey->>Voice: Start recording
    User->>Voice: Speak
    Voice->>STT: Transcribe locally or configured provider
    STT-->>Editor: Transcript
    Editor-->>User: Optional correction preview
    User->>Editor: Confirm insert
    Editor->>Tool: Insert into active app or clipboard fallback
    alt medium risk insertion policy
        Tool->>Confirmation: Request approval
        Confirmation-->>Tool: Approved
    end
    Tool->>Audit: DictationInserted
    Tool-->>User: Text inserted
```

## Local Document Flow

```mermaid
flowchart LR
    Drop[Drop file/folder] --> Allowlist[WindowsAllowlist validation]
    Allowlist --> Extract[Text extraction]
    Extract --> Chunk[Chunking]
    Chunk --> Index[Local index]
    Index --> Ask[User asks question]
    Ask --> Retrieve[Retrieve source chunks]
    Retrieve --> Answer[Answer with citations]
    Answer --> MemoryChoice[Optional save to memory]
```

Supported document types for B7:

| Type | B7 requirement |
|---|---|
| PDF | text extraction, page citation where possible |
| DOCX | paragraph extraction |
| TXT | plain ingestion |
| Markdown | section-aware ingestion |
| CSV | table summary and row-aware references |
| XLSX | sheet-aware extraction |
| Images | optional OCR-ready extension, not required for M1 |

## Research Flow

```mermaid
sequenceDiagram
    participant User
    participant ResearchUI
    participant ResearchAgent
    participant BrowserTool
    participant SourceStore
    participant Drafts
    participant Audit

    User->>ResearchUI: Research topic
    ResearchUI->>ResearchAgent: Create source-first plan
    ResearchAgent->>BrowserTool: Search and open sources
    BrowserTool-->>ResearchAgent: Source snippets and URLs
    ResearchAgent->>SourceStore: Store source metadata
    ResearchAgent->>Drafts: Generate cited summary
    Drafts->>Audit: ResearchCompleted
    Drafts-->>User: Answer with citations and confidence notes
```

## Approval Center

The Approval Center is the everyday UI for ConfirmationFlow.

It must show:

- action summary
- target app/file/service
- risk level translated to Read/Draft/Execute
- exact data that will be written or sent
- allow / deny buttons
- timeout or expiration
- audit result after decision

## Memory Control

Mass adoption requires trust. Memory must be visible.

Required screens:

- Saved memories
- Suggested memories pending approval
- Search memory
- Edit memory
- Delete memory
- Forget topic
- Export memory summary

Default behavior:

- No hidden permanent memory without user-visible control.
- Sensitive information should be flagged before saving.
- Memory writes should emit AuditLog events.

## API Surface

Initial B7 APIs:

```text
GET    /first-run/status
POST   /first-run/complete
GET    /everyday/dashboard
POST   /dictation/start
POST   /dictation/stop
POST   /dictation/insert
POST   /documents/ingest
GET    /documents
DELETE /documents/{document_id}
POST   /documents/chat
POST   /research/run
POST   /drafts/create
GET    /approvals
POST   /approvals/{id}/approve
POST   /approvals/{id}/deny
GET    /memory/items
PATCH  /memory/items/{id}
DELETE /memory/items/{id}
POST   /memory/forget
```

## Audit Events

B7 adds these user-facing events:

| Event | Purpose |
|---|---|
| `FirstRunCompleted` | Setup finished |
| `DictationStarted` | Recording started |
| `DictationInserted` | Text inserted into app or clipboard |
| `DocumentIngested` | Local document added |
| `DocumentRemoved` | Local document removed |
| `DocumentQuestionAnswered` | Source-linked answer generated |
| `ResearchCompleted` | Research task finished |
| `DraftCreated` | Email/message/note draft generated |
| `ApprovalGranted` | User approved action |
| `ApprovalDenied` | User denied action |
| `MemorySaved` | User-visible memory saved |
| `MemoryDeleted` | Memory item deleted |
| `MemoryForgottenByTopic` | Topic-level deletion completed |

## Security Model

B7 must not become a hidden automation agent.

Rules:

- microphone default off
- push-to-talk baseline
- no hidden document upload
- local document processing by default
- cloud provider use must be explicit
- all file scopes pass WindowsAllowlist
- write/send/click actions require approval
- every approval decision writes to AuditLog
- memory has visible controls

## Performance Targets

| Flow | Target |
|---|---:|
| First-run setup complete | under 5 minutes |
| Dictation start latency | under 500 ms after hotkey |
| Short dictation transcription | under 3 seconds after stop on recommended hardware |
| Small PDF ingestion | under 20 seconds |
| Document chat answer | under 10 seconds after indexing |
| Approval center load | under 1 second |
| Diag readiness check | under 10 seconds |

## Definition of Done

B7 is production-ready when:

- a normal Windows user can install and complete first-run setup without terminal use
- dictation works into at least three common applications
- local document chat supports PDF, DOCX, TXT, Markdown, CSV and XLSX
- document answers include source references
- browser research produces cited summaries
- draft writer creates reviewable outputs only
- Approval Center controls all medium/high-risk actions
- memory viewer allows edit, delete and forget
- diagnostics are written in plain language
- telemetry is off by default
- release smoke test covers the full everyday flow
