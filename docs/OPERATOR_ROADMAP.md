# JARVIS Operator Roadmap

Pflicht fuer Coding-KIs:

```text
Lies zuerst docs/AI_OPERATOR_BRIEFING.md.
Diese Datei erklaert Zielbild, Benchmark-Impulse, Sicherheitsgrenzen und die richtige Implementierungsreihenfolge.
Wenn Code oder Architektur aus oeffentlichen Projekten uebernommen werden soll, lies zusaetzlich docs/CODE_REUSE_PROMPT.md.
```

Diese Roadmap ist der naechste verbindliche Arbeitsplan nach der Iron-Man-Frontend-Serie. JARVIS sieht jetzt nach Operator-Console aus und kann per Voice antworten. Die naechste Stufe ist nicht mehr Oberflaeche, sondern echte Operator-Faehigkeit:

1. erinnern
2. handeln
3. praesent bleiben

Reihenfolge:

```text
O1 Memory MVP -> O2 Tool Engine MVP -> O3 Ambient Frontend
O4 Memory Vector Search -> O5 Approval Write Tools -> O6 Tray Daemon
O7 Memory Editor -> O8 Multi-Step Plans -> O9 Proactive Triggers
```

Ambient Mode kommt bewusst nicht zuerst. Ein Assistent, der immer zuhoert, aber wenig Kontext und keine sichere Handlungsschicht hat, wirkt schnell wie Spielerei oder Risiko.

## Benchmark-Impulse aus aehnlichen Projekten

Nach O1-O9 ist JARVIS nicht mehr nur Chat, sondern ein lokaler Operator-Kern. Der naechste Schritt ist, gezielt die staerksten Muster anderer lokaler AI-Assistant-Projekte zu uebernehmen, ohne JARVIS zu ueberladen oder die Sicherheitsregeln aufzuweichen.

Referenzpunkte:

| Projekt / Muster | Was dort stark ist | Was JARVIS uebernehmen sollte | Grenze fuer JARVIS |
|---|---|---|---|
| AnythingLLM | Workspaces, lokale Modelle, RAG, Agent Skills, Erweiterungen | Workspace Layer fuer Arbeit, SAP/VDE, Lernen, Code, Privat und System | Kein generischer App-Baukasten als Haupt-UI |
| DecisionsAI | Step Runner, Voice, Snippets, Desktop-Agent, Remote Control | Runbook Runner, wiederholbare Operator-Plaene, sichere Snippets | Kein Remote-Control ohne explizite Aktivierung |
| DesktopCtl | Klare Desktop-Observe/Control API fuer Screen, Maus, Tastatur | Desktop Observe zuerst: Fensterliste, aktives Fenster, Screenshot-Metadaten | Keine unbestaetigten Click/Type/Delete Aktionen |
| OpenOcto | Personas, Memory, Voice-Kalibrierung, Backend-Auswahl | Persona/Profile pro Workspace und Voice-Profil pro Modus | Keine Persona-Spielerei auf der Startseite |
| Zenii | Lokaler API-Kern, Plugin-System, Scheduling, Memory | Lokaler Plugin-/Skill-Manager mit Risikoanzeige und Zeitplaenen | Keine Marketplace-Ausfuehrung ohne Review |
| WindOp-artige Operatoren | Windows-Fokus, Shell, Desktop Control, Memory | Windows-Operator-Faehigkeiten mit Approval-Gates | Shell bleibt HIGH-Risk, kein Blindlauf |
| OpenClaw-artige Agenten | Skills, Messaging-Kanaele, persistent memory, Tool-Execution | Skill-System staerken und Kanaele spaeter optional anbinden | Messaging/Remote bleibt opt-in |
| MemX / lokale Memory-Forschung | Erklaerbare lokale Langzeit-Memory | Memory-Quellen, Confidence, "Warum weisst du das?", Forget by topic | Keine halluzinierten Erinnerungen ohne Quelle |
| AURA / Voice-Agent-Pipelines | Voice -> Tool Use -> TTS als echter Loop | Sprachbefehle koennen Plaene ausloesen und Fortschritt vorlesen | Kein Always-on als Default |

Zusatzmuster aus tieferer Recherche:

| Projekt / Muster | Was dort stark ist | Konkrete Ableitung fuer JARVIS | Prioritaet |
|---|---|---|---|
| Thoth | Local-first Desktop Assistant mit Memory, Tools, Workflows, MCP, Provider-Routing und lokaler Voice | Context Studio: aktive Dateien, Memory, Tools, Provider und Skills vor jeder Aktion sauber zusammensetzen | W11 |
| Remnic | Lokale Agent-Memory mit Markdown/YAML als Source of Truth, Hybrid Search, Projekt-Scope, Recall-Observability | Memory nicht nur speichern, sondern versionierbar, grepbar, erklaerbar und workspace-scoped machen | W5/W12 |
| Runcore | Agent-Runtime mit Memory, Whiteboard, Vouchers, Alerts und Open Loops | Open-Loop-Radar fuer Aufgaben, Erinnerungen, Blocker und offene Zusagen | W9 |
| Cortask / lokale Workspace-Agenten | Isolierte Workspaces mit eigenen Dateien, Credentials, Chat-Verlauf und Memory | Workspace-Isolation wird Sicherheitsgrenze, nicht nur UI-Filter | W1/W10 |
| Lindai-artige Desktop-Agenten | Lokale Datei-Aktionen mit Access-Level und optionalen Custom Skills | Tool-Rechte pro Workspace: none, read, write, full | W10 |
| Omni-artige Desktop-Assistenten | Personen, Projekte, Dateien, Apps und Webseiten als taggbare Entitaeten | Entity Graph fuer People/Projects/Files/Apps statt reiner Chat-Suche | W12 |
| Khoj | Self-hostable Second Brain, eigene Agents, Scheduling, Deep Research, Docs/Web/Apps | Agenten duerfen eigene Wissensbasis, Tools und Modelle bekommen, aber sichtbar im Workspace | W4/W11 |
| Letta / Mem0 / Supermemory | Stateful Agents, scoped memory, Memory API, Tags, Graph/Container, Webhooks/OCR | Memory-Kernel mit Scopes: user, workspace, session, agent, run | W5/W12 |
| SideSeat / Workstream-artige Dev-Workbench | Tool Calls, Modellantworten und Prompts in einer Timeline mit Observability | Operator-Timeline als Debug-/Audit-Sicht fuer Plan, Tool, Memory und Modell | W2/W8 |
| MCPTotal / MCP-Hosts | Zentralisierte Tool-Verwaltung und Tool-Vertrauen | MCP-Server erst importieren, testen, risk-leveln, dann aktivieren | W4/W10 |

Abgeleitete Produktprinzipien:

- JARVIS bleibt local-first und kontrollierbar.
- Normale Chats und Operator-Aktionen werden sichtbar getrennt.
- Riskante Tools brauchen immer Freigabe.
- Memory muss erklaerbar, editierbar und loeschbar bleiben.
- Memory hat Scopes: user, workspace, session, agent und run.
- Memory braucht Source of Truth: rohe Eintraege bleiben lesbar, Indexe sind rebuildbar.
- Jede Kontext-Injektion braucht Quelle, Zeit und Grund.
- Vor jeder Tool-Ausfuehrung gibt es Context Assembly: Workspace, Memory, aktive App, relevante Dateien, erlaubte Tools.
- Tool- und Datei-Rechte werden pro Workspace begrenzt: none, read, write, full.
- Credentials gehoeren in einen Vault, nie in Plain JSON, Logs, Prompts oder sichtbare UI.
- Offene Schleifen brauchen Rate Limits, Quiet Hours und klare Herkunft.
- Neue Macht kommt als Modul/Panel, nicht als vollgestopfte Startseite.
- Voice, Desktop Control und Remote Control werden nie still im Hintergrund aktiviert.

## W1-W5: Benchmark-Upgrades nach O1-O9

Diese neue Upgrade-Linie baut auf dem gemergten Operator-Stack auf. Sie ist bewusst nach Nutzen und Risiko sortiert.

```text
W1 Workspace Layer -> W2 Runbook Runner -> W3 Desktop Observe
W4 Skill Manager -> W5 Memory Explainability
```

### W1: Workspace Layer

Inspiration: AnythingLLM Workspaces, OpenOcto Profile.

Ziel:

JARVIS trennt Arbeit, SAP/VDE, Lernen, Code, Privat und System sauber voneinander. Sessions, Memory, Tool-Kontext und UI-Filter bekommen einen aktiven Workspace.

Akzeptanzkriterien:

- `GET /workspaces` liefert Default-Workspaces.
- `POST /workspaces`, `PATCH /workspaces/{id}`, `DELETE /workspaces/{id}` sind vorhanden.
- Chat akzeptiert optional `workspace_id`.
- Conversations speichern `workspace_id` rueckwaertskompatibel.
- `/memory/sessions`, `/memory/search` und `/memory/editor` koennen nach Workspace filtern.
- Frontend hat einen kompakten Workspace Switcher.
- Neuer Chat bleibt im aktiven Workspace.
- Startseite bleibt clean.

Aufwand: 4-6 Personentage.

### W2: Runbook Runner

Inspiration: DecisionsAI Step Runner, agentische Workflows.

Ziel:

O8-Plaene werden speicherbar, wiederholbar und bedienbar. JARVIS kann aus einem Plan ein Runbook machen, das der Nutzer Schritt fuer Schritt kontrolliert.

Akzeptanzkriterien:

- Plaene koennen gespeichert und geladen werden.
- Runbooks zeigen Steps, Status, Ergebnis, Fehler und Approval-Blocker.
- Schritt wiederholen, Schritt ueberspringen und Plan abbrechen sind moeglich.
- Runbook-Ausfuehrung schreibt Audit.
- Erfolgreiche Runbooks koennen als Bericht exportiert werden.
- Keine HIGH-Aktion laeuft ohne Approval.

Aufwand: 5-8 Personentage.

### W3: Desktop Observe

Inspiration: DesktopCtl, WindOp-artige Windows Operatoren.

Ziel:

JARVIS kann den lokalen Desktop lesen, aber noch nicht blind steuern. Das ist die sichere Vorstufe zu echter Computer Control.

Akzeptanzkriterien:

- Tool `desktop.list_windows` liefert Fensterliste.
- Tool `desktop.active_window` liefert aktives Fenster.
- Tool `desktop.screenshot_meta` liefert Screenshot-Metadaten oder sicheren Pfad.
- UI zeigt Desktop Observe Status.
- Alle Desktop-Tools sind LOW oder MEDIUM, solange sie nicht klicken/tippen.
- Click/Type/Shell bleiben explizit ausserhalb dieses Blocks.

Aufwand: 5-7 Personentage.

### W4: Skill Manager

Inspiration: AnythingLLM Agent Skills, OpenClaw/OpenOcto Skill-Systeme, Zenii Plugin-System.

Ziel:

JARVIS Skills werden nicht nur Dateien, sondern kontrollierbare lokale Erweiterungen mit Status, Risiko und Testlauf.

Akzeptanzkriterien:

- Skill Manager UI listet Skills aus `SKILL.md`.
- Skills koennen aktiviert/deaktiviert werden.
- Trigger koennen getestet werden.
- Benoetigte Tools und Risk-Level sind sichtbar.
- Skill-Reload ist ueber UI moeglich.
- Neue Skills bleiben lokal und werden nicht automatisch aus fremden Quellen ausgefuehrt.

Aufwand: 4-7 Personentage.

### W5: Memory Explainability

Inspiration: MemX, lokale agentische Memory-Systeme.

Ziel:

JARVIS kann erklaeren, warum er etwas weiss, wann er es gelernt hat und wie man es gezielt vergessen laesst.

Akzeptanzkriterien:

- Memory-Treffer zeigen Quelle, Zeit, Workspace und Confidence.
- Chat kann "Warum weisst du das?" beantworten.
- "Vergiss alles zu X" sucht passende Eintraege vor und verlangt Bestaetigung.
- Memory-Deletes landen im Audit.
- Memory-Zusammenfassung pro Workspace ist sichtbar.
- Kein Memory wird ohne Quelle als Fakt injiziert.

Aufwand: 5-8 Personentage.

### W6-W8: Spaetere High-Impact-Erweiterungen

Diese Punkte sind wertvoll, aber riskanter. Sie kommen erst nach W1-W5.

| Block | Ziel | Warum spaeter |
|---|---|---|
| W6 Voice Plan Control | Voice kann Runbooks starten, pausieren und Status vorlesen | braucht stabile Runbooks |
| W7 Remote/LAN Control | JARVIS ueber lokalen Web-Link oder Remote-Key bedienen | braucht harte Auth und Audit |
| W8 Desktop Control | kontrolliertes Click/Type/App-Control | braucht Desktop Observe und Approval UX |

### W9-W12: Spaeterer Benchmark-Backlog

Diese Punkte sind aus der tieferen Benchmark-Recherche abgeleitet. Sie sind nicht vor W1-W5 dran, aber sie geben den naechsten Ausbaupfad vor.

| Block | Ziel | Warum wichtig | Voraussetzung |
|---|---|---|---|
| W9 Open-Loop Radar | Offene Zusagen, Blocker, Erinnerungen, Alerts und Whiteboard zentral sichtbar machen | JARVIS wird proaktiv nuetzlich, ohne sofort Desktop-Control zu brauchen | O9 Proaktive Trigger, W1 Workspaces |
| W10 Credential & Permission Vault | Credentials, Tool-Rechte und Workspace-Access-Level sicher verwalten | Ohne Vault sind Remote, Email, Kalender, MCP und Desktop-Control zu riskant | W1 Workspaces, O5 Approval |
| W11 Context Assembly Engine | Vor jeder Antwort/Aktion strukturiert Kontext aus Workspace, Memory, Dateien, aktiver App und Skills bauen | Der Agent wird besser, weil er nicht blind auf Chat-Verlauf reagiert | W1, W3, W4, W5 |
| W12 Entity Graph & Tags | Personen, Projekte, Dateien, Apps, Gesprache und Entscheidungen als Entitaeten verknuepfen | Suchen, Erinnern und Planen werden operator-tauglich statt keyword-lastig | W5 Memory Explainability |

### W9: Open-Loop Radar

Inspiration: Runcore Alerts/Open Loops, Khoj Scheduling.

Ziel:

JARVIS erkennt und verwaltet offene Schleifen: versprochene Aufgaben, wartende Entscheidungen, Reminder, blockierte Runbooks und wiederkehrende Checks.

Akzeptanzkriterien:

- `GET /open-loops` listet offene Schleifen nach Workspace.
- `POST /open-loops` erstellt manuelle Schleifen.
- `PATCH /open-loops/{id}` setzt Status, Faelligkeit, Prioritaet und Quelle.
- Chat kann "Was ist noch offen?" workspace-bezogen beantworten.
- Proaktive Trigger duerfen nur aus erlaubten Open Loops entstehen.
- Quiet Hours und Rate Limits gelten immer.
- Jeder automatische Hinweis erklaert Quelle und Grund.

Aufwand: 5-8 Personentage.

### W10: Credential & Permission Vault

Inspiration: Cortask-Workspace-Isolation, Lindai Access-Level, MCP-Host Tool Trust.

Ziel:

JARVIS bekommt eine sichere Verwaltungsflaeche fuer Credentials, Tool-Rechte und Workspace-Zugriff. Damit werden Email, Kalender, Remote, MCP und Desktop-Control kontrollierbar.

Akzeptanzkriterien:

- Vault speichert Secrets nur lokal und nie im Klartext in Logs, Prompts oder UI.
- Tools deklarieren benoetigte Credentials und Access-Level.
- Workspaces koennen Tool-Zugriff auf none/read/write/full setzen.
- UI zeigt Credential-Status: fehlt, vorhanden, abgelaufen, fehlerhaft.
- HIGH-Risk-Tools brauchen weiterhin Approval, auch wenn ein Credential vorhanden ist.
- Audit loggt Nutzung eines Credentials ohne Secret-Wert.

Aufwand: 7-12 Personentage.

### W11: Context Assembly Engine

Inspiration: Thoth Context Studio, Omni Entity Context, Khoj Agent Knowledge.

Ziel:

JARVIS baut vor Antworten und Tool-Plaenen einen expliziten Kontextblock: aktueller Workspace, relevante Memory, aktive App, letzte Dateien, Skill-Hinweise, erlaubte Tools und Risk-Level.

Akzeptanzkriterien:

- Neuer Service `context_assembly` liefert ein strukturiertes Context Bundle.
- Bundle enthaelt Quellen und Begruendung fuer jeden Kontextteil.
- Chat, Runbooks und Tool-Plans nutzen denselben Context Builder.
- UI-Debugansicht zeigt "Welche Informationen nutze ich gerade?"
- Token-Budget begrenzt Memory/Dateien/Skill-Hinweise.
- Kein Kontext ohne Workspace- und Source-Metadaten.

Aufwand: 6-10 Personentage.

### W12: Entity Graph & Tags

Inspiration: Omni Tags, Supermemory Container Tags, Mem0 Scoped Memory, Letta Stateful Agents.

Ziel:

JARVIS erkennt wichtige Entitaeten und verknuepft sie: Personen, Projekte, Dateien, Apps, Entscheidungen, Aufgaben und Gespraeche.

Akzeptanzkriterien:

- Lokale Entity-Tabelle mit Typ, Name, Aliases, Workspace und Quelle.
- Memory, Sessions, Files und Open Loops koennen Tags/Entities tragen.
- `/entities/search?q=` findet verknuepfte Informationen.
- Memory Editor zeigt Entitaeten und erlaubt Korrektur.
- "Vergiss Projekt X" zeigt alle betroffenen Sessions, Memory und Entities vor dem Loeschen.
- Graph-Index ist rebuildbar.

Aufwand: 8-14 Personentage.

## O1-O3: Persistent Memory and Knowledge

### Entscheidung

JARVIS bekommt ein Drei-Tier-Memory:

```text
Working Memory     aktuelle Session im ConversationStream
Short-Term Memory  letzte Tage, verdichtete Summary und wichtige Fakten
Long-Term Memory   lokale Vektor-Suche ueber Sessions, Dokumente und Fakten
```

Empfehlung:

| Thema | Entscheidung |
|---|---|
| Vector Store | `sqlite-vec` |
| Embeddings | lokal, multilingual, sentence-transformers |
| Prompt Injection | Short-Term Summary plus max. 5 relevante Treffer |
| Memory Write | jeden Turn speichern, Fakten nur per Extractor oder "Merke dir" |
| Episodic/Semantic | getrennte Tabellen |
| Kontrolle | `/memory` Modal mit Anzeigen, Bearbeiten, Loeschen, Export |

Warum `sqlite-vec`: Windows-Standalone, keine Server-Komponente, backup-freundlich, klein genug fuer lokalen Einzelplatzbetrieb. Chroma, LanceDB und Qdrant bleiben spaetere Optionen, sind fuer den aktuellen Stand aber zu schwer.

### Architektur

```mermaid
flowchart TD
  Turn["Chat / Voice Turn"] --> Working["Working Memory"]
  Working --> SessionDB["SQLite sessions"]
  SessionDB --> Summary["Session summarizer"]
  Summary --> Short["Short-Term Summary"]
  SessionDB --> Embed["Local embedding pipeline"]
  Embed --> Vec["sqlite-vec"]
  Short --> Prompt["Prompt Context Builder"]
  Vec --> Retrieve["Memory Retriever"]
  Retrieve --> Prompt
  Editor["/memory Modal"] --> SessionDB
  Editor --> Vec
```

### PR-Slices

#### O1: Session Memory MVP

Akzeptanzkriterien:

- Messages werden pro Session in SQLite persistiert.
- Session-ID bleibt ueber Reload erhalten.
- `GET /memory/sessions` listet Sessions.
- `GET /memory/session/{id}` liefert Verlauf.
- `DELETE /memory/session/{id}` loescht Verlauf.
- Prompt bekommt die letzten relevanten Messages der aktiven Session.
- ConversationStream kann alte Session wieder anzeigen.
- Tests fuer Store, API und Prompt-Aufbau.

Aufwand: 3-5 Personentage.

#### O4: Vector Search ueber Conversations

Akzeptanzkriterien:

- Lokales Embedding-Modell wird lazy geladen.
- Messages und Summaries werden eingebettet.
- `GET /memory/search?q=` liefert Treffer mit Quelle und Zeit.
- Prompt nutzt Short-Term Summary plus max. 5 Treffer.
- Fallback ohne Embedding-Modell: Keyword-Suche.
- Keine Cloud-Embeddings im Default.

Aufwand: 5-8 Personentage.

#### O7: Memory Editor UI

Akzeptanzkriterien:

- Slash `/memory` oeffnet Memory-Modal.
- Facts und Sessions sind sichtbar.
- Facts koennen editiert, geloescht und exportiert werden.
- "Vergiss X" loescht passende Fakten und Vektoren.
- Memory-Write kann deaktiviert werden.
- Memory-Delete erzeugt Audit-Eintrag.

Aufwand: 4-6 Personentage.

### Risiken

| Risiko | Mitigation |
|---|---|
| Privacy-Vertrauensverlust | Memory default sichtbar machen, Loeschen vor Auto-Memory priorisieren |
| Halluzinierte Erinnerungen | Nur Memory mit Quelle/Zeit injizieren |
| Storage-Wachstum | Retention, Session-Compaction, Reindex-Funktion |

## O2-O8: Tool Execution and Agent Engine

### Entscheidung

JARVIS bekommt eine eigene provider-neutrale Tool-Execution-Schicht. Anthropic Tool-Use kann spaeter als Adapter dienen, aber die Tool Registry bleibt JARVIS-eigen.

ToolCall Envelope:

```json
{
  "tool": "filesystem.read_text",
  "args": {},
  "reason": "Warum dieses Tool noetig ist",
  "risk": "low",
  "requires_approval": false
}
```

Empfehlung:

| Thema | Entscheidung |
|---|---|
| Tool-Protokoll | eigenes JARVIS Envelope |
| Tool-Definition | Pydantic Input/Output Models plus Registry |
| Execution Pattern | Plan-and-Execute mit Verify-Step |
| HIGH Risk | immer Pending Action |
| Skills | duerfen Tools referenzieren, aber nicht selbst ausfuehren |
| UI | Plan/Steps in Modal, aktueller Step im HUD/Audit |

### Architektur

```mermaid
flowchart TD
  User["User / Voice / Slash"] --> Orchestrator
  Orchestrator --> Planner["Plan Builder"]
  Planner --> Registry["Tool Registry"]
  Registry --> Gate["Risk Gate"]
  Gate -->|"LOW"| Executor["Tool Executor"]
  Gate -->|"HIGH"| Pending["Pending Action"]
  Pending --> Approval["User Approval"]
  Approval --> Executor
  Executor --> Audit["Audit Stream"]
  Executor --> Verify["Verify Step"]
  Verify --> Orchestrator
  Audit --> HUD["HUD / Tool Modal"]
```

### Erste 10 Tools

| Tool | Signatur | Risk | Wert |
|---|---|---:|---|
| `filesystem.list_dir` | `{path, limit}` | low | Dateien finden |
| `filesystem.read_text` | `{path, max_bytes}` | low | Logs und Texte lesen |
| `filesystem.search` | `{query, root, limit}` | low | lokale Suche |
| `knowledge.search` | `{query, limit}` | low | Wissen nutzen |
| `audit.search` | `{query, since, limit}` | low | Verlauf finden |
| `diagnostics.run_check` | `{scope}` | low | System pruefen |
| `calendar.create_draft` | `{title, start, end, notes}` | medium | Termin vorbereiten |
| `email.create_draft` | `{to, subject, body}` | medium | Mail vorbereiten |
| `filesystem.write_text` | `{path, content}` | high | Datei schreiben |
| `shell.run_approved` | `{command, cwd, timeout}` | high | Reparatur/Build nach Freigabe |

Keine Delete-Tools im MVP.

### PR-Slices

#### O2: Tool Engine MVP mit Read-Only Tools

Akzeptanzkriterien:

- ToolCall Envelope ist definiert.
- Registry liefert JSON Schema.
- Engine kann LOW Tools ausfuehren.
- Tools: `filesystem.list_dir`, `filesystem.read_text`, `diagnostics.run_check`.
- `/tools/run` nutzt die Engine fuer LOW Tools.
- Audit-Stream zeigt start/success/error.
- Keine Schreibaktion ist moeglich.

Aufwand: 5-7 Personentage.

#### O5: Approval Flow fuer Write Tools

Akzeptanzkriterien:

- HIGH Tools erzeugen Pending Action.
- UI zeigt Confirm/Reject.
- Bestaetigung fuehrt Aktion aus.
- Ablehnung stoppt Plan sauber.
- Tools: `email.create_draft`, `filesystem.write_text`, `calendar.create_draft`.
- Alle HIGH-Aktionen landen im Audit.

Aufwand: 5-8 Personentage.

#### O8: Multi-Step Plans und Live-HUD

Akzeptanzkriterien:

- Plan hat Steps mit Status `pending/running/done/error/blocked`.
- Engine stoppt bei Fehler und fragt oder replanned einmal.
- ConversationStream zeigt Tool-Fortschritt.
- HUD zeigt aktuellen Step.
- Max-Step-Limit verhindert Endlosschleifen.
- Tests fuer Fehler in Step 2 und Approval in Step 3.

Aufwand: 7-10 Personentage.

### Risiken

| Risiko | Mitigation |
|---|---|
| Loop-Lock | max. Steps, max. Tool Calls, max. Replan = 1 |
| Permission-Escalation | zentrale Risk-Gates, keine direkte Tool-Ausfuehrung aus Skills |
| Kostenexplosion | Tool-Plans klein halten, Token-Budget, lokale Verifikation fuer LOW Steps |

## O3-O9: Ambient Mode

### Entscheidung

Ambient Mode startet sichtbar und freiwillig. Always-on kommt erst, wenn Memory und Tool-Safety stehen.

Empfehlung:

| Thema | Entscheidung |
|---|---|
| Wakeword Engine | openWakeWord fuer Daemon |
| A1 Lauf-Ort | Frontend sichtbarer Wake-Modus |
| A2 Lauf-Ort | Python Tray Daemon |
| Tray | `pystray`, Electron spaeter |
| Privacy | Default OFF, MIC LIVE sichtbar, Audit, Kill-Switch |
| Proaktivitaet | nur whitelisted Trigger |

Porcupine ist technisch gut, braucht aber Account/Key. openWakeWord passt besser zu local-first. Snowboy ist raus, weil deprecated.

### Architektur

```mermaid
flowchart TD
  Tray["System Tray"] --> Backend["FastAPI"]
  Backend --> Presence["Presence WebSocket"]
  Frontend["Iron-Man UI"] --> Indicator["MIC OFF / MIC LIVE"]
  Indicator --> Wake["Wakeword"]
  Wake --> STT["Whisper STT"]
  STT --> CommandBus
  CommandBus --> Orchestrator
  Orchestrator --> TTS["edge-tts / Piper"]
  Backend --> Triggers["Reminder / Update / Diagnostic"]
  Triggers --> Notify["HUD / Tray Toast / optional TTS"]
```

### PR-Slices

#### O3: Frontend Ambient Mode

Akzeptanzkriterien:

- Settings hat `Ambient Listening`, default OFF.
- MIC OFF/MIC LIVE ist permanent sichtbar.
- Wakeword-Stub kann Orb auf `listening` setzen.
- Keine Aufnahme ohne sichtbaren Zustand.
- Start/Stop landet im Audit.
- Browser-Permission-Fehler wird klar angezeigt.
- Kill-Switch stoppt sofort.

Aufwand: 4-6 Personentage.

#### O6: Tray und Always-On Daemon

Akzeptanzkriterien:

- Tray kann Backend/Frontend oeffnen oder laufenden Backend-Status zeigen.
- openWakeWord laeuft lokal.
- Wakeword triggert Whisper-Aufnahme.
- Tray-Menue: Open JARVIS, Mic Off, Pause 1h, Exit.
- START_JARVIS kann optional Tray-Modus starten.
- CPU-Budget wird geloggt.
- Kein Roh-Audio wird gespeichert.

Aufwand: 8-12 Personentage.

#### O9: Proaktive Trigger Engine

Akzeptanzkriterien:

- Trigger Registry fuer reminder, update, diagnostic, task_done.
- Trigger pro Kategorie aktivierbar/deaktivierbar.
- Notifications gehen an HUD, Tray Toast und optional TTS.
- Quiet Hours.
- Rate Limit pro Stunde.
- Jeder proaktive Ping ist im Audit sichtbar.
- "Warum meldest du dich?" zeigt Quelle.

Aufwand: 6-9 Personentage.

### Risiken

| Risiko | Mitigation |
|---|---|
| Privacy-Verlust | Default OFF, sichtbare Indicator, Audit, Kill-Switch, kein Roh-Audio |
| CPU-Drain | low-power Modus, Pause-Modus, kein permanentes Whisper |
| Notification-Spam | Quiet Hours, Rate Limits, nur whitelisted Trigger |

## Naechster konkreter Einstieg

Der naechste PR sollte **W12 Entity Graph & Tags** sein.

Erledigter Stand:

- W1 Workspace Layer: erledigt (PR #86)
- W2 Runbook Runner: erledigt (PR #88)
- W3 Desktop Observe: erledigt (PR #89)
- W4 Skill Manager: erledigt (PR #90)
- W5 Memory Explainability: erledigt
- W6 Voice Plan Control: erledigt
- W7 Remote/LAN Control: erledigt
- W8 Desktop Control: erledigt
- W9 Open-Loop Radar: erledigt
- W10 Credential & Permission Vault: erledigt
- W11 Context Assembly Engine: erledigt (PR #87)

Warum W12 als naechstes:

- W1-W5 bilden jetzt die kontrollierte Basis aus Workspace, Runbook, Desktop Observe, Skills und erklaerbarer Memory.
- Voice kann Runbooks bereits starten, pausieren und Status vorlesen.
- W7 liefert LAN/Remote-Status, Auth, Audit und Opt-in, aber keine Fernsteuerung.
- W8 liefert kontrolliertes Desktop Click/Type mit sichtbarem Plan, Approval-Gate und Audit.
- W9 macht offene Punkte, Reminder und blockierte Freigaben sichtbar.
- W10 liefert Provider-/Credential-Status und Workspace-Tool-Rechte.
- W12 verknuepft jetzt die verstreuten Objekte aus Memory, Open Loops, Dateien und Workspaces zu nutzbaren Entitaeten.

Branch:

```text
feat/operator-w12-entity-graph-tags
```

Nicht jetzt starten:

- Remote Control ohne Auth-Konzept
- Skill Marketplace ohne Review
- Open-Loop-Autopilot ohne Quiet Hours und Rate Limits
- MCP-Server automatisch aktivieren

## Master Prompt fuer Python/FastAPI Coding-KIs

Nutze diesen Prompt, wenn eine andere KI den naechsten Backend-/Fullstack-Block bauen soll.

```text
Du bist ein erfahrener Senior Python/FastAPI Entwickler mit starker Erfahrung in lokalen KI-Agenten, SQLite, sicherer Tool-Ausfuehrung, Windows-Deployment und React/TypeScript Integration.

Projekt:
JARVIS Windows Standalone
Repo:
https://github.com/xpozer/jarvis-windows-standalone

Pflichtlekture vor Aenderungen:
1. docs/AI_OPERATOR_BRIEFING.md
2. docs/OPERATOR_ROADMAP.md
3. PROJECT_STATUS.md
4. CHANGELOG.md

Arbeitsmodus:
- Arbeite direkt im Repo.
- Keine Theorie-Antworten.
- Keine Pseudocode-Antworten.
- Keine halben Snippets.
- Implementiere vollstaendige, lauffaehige Aenderungen.
- Schreibe Tests zuerst und lasse sie rot laufen.
- Halte Aenderungen klein, rueckwaertskompatibel und gut reviewbar.
- Bestehende API-Routen und Response-Formate duerfen nicht brechen.
- Keine neuen externen Dependencies ohne harten Grund.
- Deutsche UI-Texte und Log-Meldungen beibehalten.
- Die JARVIS/Iron-Man-Optik erhalten.
- Die Startseite bleibt clean: Chat, Orb, Systemstatus, Quick Actions.
- Neue Funktionen kommen als eigene Module, Panels oder klar begrenzte Bereiche.

Naechster Block:
W1 Workspace Layer

Ziel:
JARVIS soll Arbeitsbereiche bekommen, damit Sessions, Memory, Tool-Kontext und UI-Filter nicht mehr global vermischt werden.

Default Workspaces:
- arbeit
- sap_vde
- lernen
- code
- privat
- system

Backend-Ziel:
Baue eine kleine robuste Workspace-Schicht.

Empfohlene Datei:
backend/services/runtime/workspaces.py

Workspace-Felder:
- id: string
- name: string
- description: string
- icon: string optional
- color: string optional
- is_default: bool
- created_at
- updated_at

Persistenz:
- Nutze die bestehende Runtime SQLite DB.
- Keine neue Datenbank.
- Migration muss robust sein.
- Bestehende lokale Daten duerfen nicht kaputtgehen.

Endpoints:
GET /workspaces
POST /workspaces
PATCH /workspaces/{workspace_id}
DELETE /workspaces/{workspace_id}

Regeln:
- Default Workspaces duerfen nicht versehentlich geloescht werden, ausser explizit sicher erlaubt.
- Wenn kein workspace_id gesetzt ist, nutze einen Default wie "arbeit".
- API bleibt rueckwaertskompatibel.

Conversations erweitern:
Datei:
backend/services/runtime/conversations.py

Erweitere chat_sessions um workspace_id.

Anpassen:
- ensure_session(...)
- append_turn(...)
- list_sessions(...)
- get_session(...)
- search_messages(...)
- list_sessions_with_messages(...)

Neue Filter:
GET /memory/sessions?workspace_id=...
GET /memory/search?q=...&workspace_id=...
GET /memory/editor?workspace_id=...

Chat erweitern:
Datei:
backend/routes/local_chat.py

ChatRequest akzeptiert optional:
workspace_id: string | None

/api/chat und /api/chat/stream:
- lesen workspace_id
- speichern workspace_id in Conversations
- geben workspace_id in Response/Meta zurueck
- Memory-Kontext nutzt denselben Workspace

Frontend-Ziel:
Baue einen kompakten Workspace Switcher.

Anforderungen:
- Nicht als grosse neue Startseite bauen.
- Kompakt oben, in Sidebar oder bestehendem Header.
- activeWorkspaceId in React State.
- localStorage Persistenz.
- Chat Requests senden workspace_id mit.
- Sessions laden passend zum Workspace.
- MemoryEditorPanel nutzt workspace_id.
- Neuer Chat bleibt im aktiven Workspace.

Mindesttests:
Datei:
tests/backend/test_operator_workspaces.py

Tests:
1. GET /workspaces liefert Default Workspaces.
2. POST /workspaces legt einen Workspace an.
3. PATCH /workspaces/{id} aktualisiert Name/Beschreibung.
4. Chat speichert eine Session mit workspace_id.
5. /memory/sessions?workspace_id=code liefert nur Code-Sessions.
6. /memory/search?q=...&workspace_id=... sucht nur im Workspace.
7. Ohne workspace_id bleibt altes Verhalten gueltig.

Verifikation:
Fuehre aus:

python -m pytest
cd frontend
npm run typecheck
npm run build

Erwartung:
- Alle Tests gruen.
- TypeScript gruen.
- Build gruen.
- Vite Chunk-Warnung ist aktuell kein Blocker.

Dokumentation:
Aktualisiere:
- CHANGELOG.md
- PROJECT_STATUS.md
- docs/OPERATOR_ROADMAP.md falls der naechste Schritt angepasst werden muss

Commit:
feat: add workspace layer

Antwort nach Abschluss:
Deutsch, kurz und konkret:
- Was wurde gebaut?
- Welche Dateien sind wichtig?
- Welche Tests liefen?
- Wie kann der Nutzer lokal testen?

Nicht bauen in W1:
- Desktop Click/Type Control
- Remote Control
- Skill Marketplace
- Always-on Wakeword
- Shell/Delete Tools
- grosse UI-Rewrites
```
