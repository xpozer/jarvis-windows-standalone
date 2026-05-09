# JARVIS Operator Roadmap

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

Der naechste PR sollte **Operator-Stack Review und Merge** sein.

Warum:

- O1 bis O9 liefern Memory, Memory-Kontrolle, sichere Tools, Approval-Gates, Tray-Erreichbarkeit, sichtbare Tool-Plans und kontrollierte proaktive Hinweise.
- Die Phase ist inhaltlich komplett; jetzt zaehlt Integration statt neuer Scope.
- Die Draft-PRs sollten in Reihenfolge geprueft und gemergt werden, damit `main` wieder einen zusammenhaengenden Operator-Stand hat.
- Danach kann entschieden werden, ob Vector-Memory, echter Wakeword-Daemon oder Tool-Plan-LLM-Parsing der naechste grosse Schritt wird.

Branch:

```text
main
```

Nicht jetzt starten:

- Always-on Wakeword
- Shell/Delete Tools
- automatische Semantic Memory Writes ohne Editor
