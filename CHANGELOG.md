# Changelog

Alle nennenswerten Änderungen an diesem Projekt werden in dieser Datei dokumentiert.

Das Format orientiert sich an Keep a Changelog. Versionen folgen dem Projektstand B1 bis B6 und den Build Versionen von JARVIS.

## [Unreleased]

### Added

- B8 SkillCompat Manifest Registry foundation: Pydantic manifest models, schema version validation, permission-to-RiskLevel mapping, local installed skill registry and compat endpoints under `/skills/compat/*`.
- `SkillInstalled` AuditLog event for validated compatible skill installs.
- B8 manifest registry documentation and tests for valid manifests, invalid manifests and risk escalation.
- DiagCenter SkillCompat health check for malformed installed manifests and broken registry data.
- `docs/all-day-assistant-gap-analysis.md`: honest gap analysis across 14 dimensions for All-Day / All-People assistant positioning.
- `ROADMAP.md`: B12 All-Day Assistant Hardening block with 10 milestones (M1–M10), acceptance criteria, risks and recommended order.
- `PROJECT_STATUS.md`: synchronized to reflect B8 M1 complete / M2-M3 open, B9 foundation pushed / milestones incomplete, B10 foundation complete / follow-ups open, B11 foundation complete, B12 planned.
- `fix(wizard)`: PR #126 — restored four missing shims in `services/first_run.py` that broke CI after PR #123 merge conflict resolution.

- B8 M2 SkillCompat execution foundation: Python subprocess runner, timeout, stdout/stderr caps, sanitized env, filesystem allowlist, approval gate for medium/high risk skills and `SkillExecuted`/`SkillFailed` audit events.
- B12 M2 Workspace/Life Areas slice: Document Chat ingest/search can scope documents by `workspace_id`.
- B12 M2 Workspace/Life Areas UI slice: classic sidebar now exposes the reusable Workspace selector and keeps chat `workspace_id` routing aligned with the selected workspace.

### Fixed

- Restored legacy `/proactive/triggers` and `/proactive/trigger` operator endpoints while keeping `/api/proactive/*` routes unchanged.
- Synced `frontend/package-lock.json` with the Electron installer dependencies so `npm ci` can run in CI.

## [B6.10.0] - 2026-05-09

### Added

- W8a App & Media Control: JARVIS kann lokale Apps und Medien steuern.
- `media.play_pause`, `media.next`, `media.prev`, `media.volume_up`, `media.volume_down`, `media.mute` via Windows Media Keys (kein externer API-Key noetig).
- `media.now_playing` liest den aktuellen Track aus dem Spotify-Fenstertitel.
- `app.focus` bringt ein Fenster per Titelsuche in den Vordergrund.
- `app.start` (MEDIUM, mit Freigabe) startet eine lokale .exe.
- `app.stop` (MEDIUM, mit Freigabe) beendet einen Prozess sicher (Systemprozesse geblockt).
- Spotify Web API optional: Suche und Wiedergabe per Name ohne manuelle URI.
- `GET /spotify/status`, `POST /spotify/config`, `GET /spotify/auth-url`, `GET /spotify/auth-callback`, `GET /spotify/current`, `GET /spotify/search`, `POST /spotify/play`, `POST /spotify/pause`, `POST /spotify/resume`, `DELETE /spotify/disconnect`.
- PKCE OAuth Flow ohne Client-Secret (nur Client-ID noetig).
- Spotify-Tokens werden lokal gespeichert, nie geloggt oder in die DB geschrieben.
- `GET /app-control/status`, `GET /app-control/now-playing`.

## [B6.8.11] - 2026-05-10

### Added

- W16 Operator Run Templates MVP: `/operator/templates`, `PATCH /operator/templates/{id}` und `/operator/templates/{id}/run` ergaenzt.
- Templates speichern Name, Beschreibung, Steps, Risiko, Version, Aktivstatus und Workspace lokal in SQLite.
- Template-Starts laufen ueber die bestehende Plan Engine, Approval Gates und Operator Timeline.
- Iron-Man Shell zeigt ein kompaktes Templates-Modal mit Start-Button.

## [B6.8.10] - 2026-05-10

### Added

- W15 Run Recovery & Resume MVP: `/operator/runs/{run_id}/retry`, `/resume`, `/abort` und `/report` ergaenzt.
- Fehlerhafte Runs koennen kontrolliert auf Retry gesetzt werden; blockierte Runs koennen nach Freigabe resumed werden.
- Timeline-Modal zeigt Recovery Buttons passend zum Run-Status und kann einen lokalen Run-Bericht oeffnen.

## [B6.8.9] - 2026-05-10

### Added

- W14 Agent Run Timeline MVP: `/operator/runs`, `/operator/runs/{run_id}` und `POST /operator/runs/{run_id}/event` ergaenzt.
- Timeline speichert Start, Tool, Approval, Retry, Ergebnis und Fehler lokal in SQLite und leitet Run-Status automatisch ab.
- Plan Engine und Runbook Engine schreiben Timeline Events fuer echte mehrstufige Laeufe.
- Operator Feedback verlinkt Runs per `run_id`; anklickbare Iron-Man Trace-Chips oeffnen eine kompakte Timeline im Modal.

## [B6.8.8] - 2026-05-10

### Added

- W13 Operator-Action Feedback MVP: `/operator/feedback` und `/operator/feedback/latest` ergaenzt.
- Feedback buendelt letzten Context Bundle, Entity-Treffer, Pending Actions, offene Schleifen und Audit-Fehler in ein einheitliches Trace-Format.
- Iron-Man Conversation zeigt kompakte Operator-Trace-Chips fuer Kontext, Entities, offene Punkte, Freigaben und Fehler.

## [B6.8.7] - 2026-05-10

### Added

- W12 Entity Graph & Tags MVP: `/entities`, `/entities/search`, `/entities/rebuild`, `/entities/forget-preview` und `PATCH /entities/{id}` ergaenzt.
- Entities speichern Typ, Name, Aliases, Tags, Workspace, Quelle und Quellen-Metadaten lokal in SQLite.
- Entity Rebuild liest Gespraeche, offene Schleifen und Datei-Index ein und verknuepft Projekte/Dateien als suchbare Entitaeten.
- Context Assembly injiziert passende Entities vor Antworten in den strukturierten Kontextblock.
- Memory Editor zeigt Entity Graph, erlaubt Rebuild und einfache Korrekturen an Name, Typ, Aliases und Tags.

## [B6.8.6] - 2026-05-10

### Added

- W10 Credential & Permission Vault MVP: `/vault/status`, `/vault/credentials`, `/vault/permissions` ergaenzt.
- Provider-Credentials werden nur maskiert angezeigt; lokale Vault-Eintraege speichern keinen Klartext, sondern Hash, Maske und Metadaten.
- Tool-Registry deklariert `required_access` und `required_credentials` fuer Engine-Tools.
- Workspace-Tool-Rechte koennen `none/read/write/full` setzen und werden in `/tools/run` durchgesetzt, sobald eine Policy existiert.
- Sicherheitszentrale zeigt Credential-Vault-Status, maskierte Provider und Workspace-Policy-Hinweis.

## [B6.8.5] - 2026-05-09

### Added

- W9 Open-Loop Radar: `/open-loops`, `/open-loops/radar`, `POST /open-loops` und `PATCH /open-loops/{id}` ergaenzt.
- Radar buendelt manuelle Open Loops, offene Aufgaben, aktive Erinnerungen und Pending Actions.
- Open Loops sind workspace-filterbar und enthalten Status, Prioritaet, Quelle, Grund und Faelligkeit.
- Context Assembly injiziert offene Schleifen bei Fragen wie "Was ist noch offen?" in den Chat-Kontext.
- Aufgaben & Automationen zeigt eine neue Open-Loop-Radar-Karte mit Prioritaeten, Quellen und Chat-Aktion.

## [B6.8.4] - 2026-05-09

### Added

- W8 Desktop Control MVP: `desktop.click` und `desktop.type_text` als HIGH-Risk Tools ergaenzt.
- Desktop Control nutzt den bestehenden Approval-Flow: `/tools/run` bereitet nur vor, `/actions/confirm` fuehrt aus.
- Desktop Payloads werden vor der Freigabe validiert: keine negativen Koordinaten, nur linke/rechte Maustaste, maximal 500 Textzeichen.
- `/desktop/status` zeigt Observe, Control, Approval-Pflicht und erlaubte Desktop-Control-Tools.
- Sicherheitszentrale kann Desktop-Klick und Desktop-Text sichtbar vorbereiten; Ausfuehrung bleibt an die Bestätigung gebunden.

## [B6.8.3] - 2026-05-09

### Added

- W7 Remote/LAN Control MVP: `/remote/status`, `/remote/enable`, `/remote/disable` und `/remote/ping` ergaenzt.
- Remote/LAN bleibt bewusst status-only: keine Fernsteuerung, kein Dateizugriff, kein Shell-Zugriff.
- Remote Tokens werden nur einmal beim Aktivieren angezeigt und lokal nur als Hash gespeichert.
- Remote/LAN Aktionen schreiben Audit-Eintraege fuer Aktivierung, Deaktivierung und erfolgreiche Token-Pruefung.
- Sicherheitszentrale zeigt Remote/LAN Status, Laufzeit, Scope und Token-Ausgabe nach Aktivierung.

## [B6.8.2] - 2026-05-09

### Added

- W4 Skill Manager: Skills sind kontrollierbare lokale Erweiterungen mit Status, Risiko und Testlauf.
- Neue Skill-Felder: `active`, `risk_level`, `required_tools`, `triggers`, `description`.
- `GET /skills/{id}` liefert einzelnen Skill mit allen W4-Metadaten.
- `PATCH /skills/{id}/toggle` aktiviert oder deaktiviert einen Skill.
- `PATCH /skills/{id}/meta` aktualisiert Risk-Level, benötigte Tools und Trigger.
- `POST /skills/{id}/test-trigger` prüft Trigger-Match ohne Code auszuführen.
- Bestehende Endpoints rückwärtskompatibel: GET /skills/list, POST /skills/create, DELETE /skills/{name}, POST /skills/reload.
- Neue Skills bleiben lokal und werden nicht automatisch aus fremden Quellen ausgeführt.
- W5 Memory Explainability: `/memory/facts`, `/memory/explain`, `/memory/forget/preview` und `/memory/forget/confirm` ergaenzt.
- W5 Speicherbanken UI: Memory Editor zeigt Fakten, Workspace, Quellen, Explain-Suche und sichere Vergessen-Vorschau mit Bestaetigung.
- W6 Voice Plan Control: `POST /voice/runbook/command` erkennt gesprochene Runbook-Befehle fuer Start, Status, Pause/Abbruch, Retry und Skip.
- W6 Voice Pipeline: Push-to-Talk und Wake-Word schicken Transkripte zuerst an den Runbook-Controller; nur nicht erkannte Sprache geht normal in den Chat.

## [B6.8.1] - 2026-05-09

### Added

- W3 Desktop Observe: JARVIS kann den lokalen Windows-Desktop lesen, aber nicht steuern.
- `GET /desktop/windows` listet sichtbare Fenster mit Titel, PID und Prozessname.
- `GET /desktop/active-window` liefert das aktive Vordergrund-Fenster.
- `GET /desktop/screenshot-meta` liefert Bildschirmgröße und Zeitstempel (kein Screenshot-Inhalt).
- `GET /desktop/status` zeigt den Desktop-Observe-Status an.
- Tool-Engine: `desktop.list_windows` (LOW), `desktop.active_window` (LOW), `desktop.screenshot_meta` (MEDIUM) registriert.
- Alle Desktop-Tools sind read-only; Click/Type/Shell bleiben außerhalb dieses Blocks.

## [B6.8.0] - 2026-05-09

### Added

- W2 Runbook Runner: Pläne können als Runbooks gespeichert, geladen und wiederholt ausgeführt werden.
- `POST /runbooks` erstellt ein Runbook aus Titel, Ziel und Steps.
- `POST /runbooks/{id}/run` startet einen neuen Run mit Audit-Protokoll.
- `POST /runbooks/runs/{run_id}/retry/{step_index}` wiederholt einen fehlgeschlagenen Schritt.
- `POST /runbooks/runs/{run_id}/skip/{step_index}` überspringt einen Schritt.
- `POST /runbooks/runs/{run_id}/abort` bricht einen laufenden Run ab.
- `GET /runbooks/runs/{run_id}/report` exportiert den Run als Markdown-Bericht.
- Alle Runbook-Aktionen schreiben Audit-Einträge.
- Runbooks unterstützen `workspace_id`-Filter kompatibel zu W1.

## [B6.7.0] - 2026-05-09

> **Major-Bump:** Mit O1-O9 wechselt JARVIS von "Voice-Chat mit HUD" zu "Operator-System". Persistente Memory-Schicht, Tool-Execution mit Approval-Gates, Tray/Ambient-Modus und proaktive Trigger sind erstmalig zusammen verfuegbar. Das rechtfertigt den Sprung von B6.6.x auf B6.7.0.

### Added

- F7 Settings-Modal (PR #73): `/settings` oeffnet vollwertiges Modal mit Voice-Picker (17 deutsche edge-tts Neural-Voices), Tempo- und Tonhoehen-Sliders, Test- und Reset-Buttons. F11 .gitignore-Cleanup whitelistet `frontend/src/data/`.
- F8 Sentence-Streaming TTS (PR #74): JARVIS startet Edge-TTS satzweise sobald `. ! ?` im LLM-Stream auftaucht; AbortController stoppt laufende Fetches sauber bei Mid-Stream-Wechsel.
- F10 Piper Offline-Fallback (PR #75): Engine-Picker zwischen edge-tts (online, neural) und Piper (offline, lokal). Piper als soft-optional Pip-Dep; Thorsten-Modell wird auf Knopfdruck aus HuggingFace geladen. Backend-Service `services/piper_tts.py` und Routen `/voice/tts/engines`, `/voice/piper/download`.
- Operator Roadmap unter `docs/OPERATOR_ROADMAP.md` ergaenzt.
- Die naechste Entwicklungsphase ist in drei Linien gegliedert: Persistent Memory, Tool Execution und Ambient Mode.
- Konkrete PR-Reihenfolge O1-O9 definiert; empfohlener Einstieg ist O1 Session Memory MVP.
- O1 Session Memory MVP: neue SQLite-Conversation-Schicht und Memory-API fuer Sessions.
- O2 Tool Engine MVP: provider-neutrale Read-only Tool-Engine mit Envelope-Schema.
- O2 Tools: `filesystem.list_dir`, `filesystem.read_text` und `diagnostics.run_check` laufen ueber `/tools/run`.
- O2 Audit: Tool-Engine schreibt Start-, Success- und Error-Eintraege in den Audit-Stream.
- O3 Ambient Frontend: Ambient Listening ist als sichtbarer, default-off Frontend-Modus eingebunden.
- O3 Settings: Ambient Toggle mit MIC-LIVE-Anzeige und Kill-Switch im Iron-Man-Settings-Modal.
- O3 Audit: Ambient Start/Stop schreibt UI-Audit-Eintraege ueber `/audit/log`.
- O4 Memory Search: `GET /memory/search?q=` durchsucht persistierte Conversation-Messages lokal.
- O4 Prompt Context: Chat injiziert maximal fuenf relevante fruehere Gespraeche als Memory-Kontext.
- O5 Approval Write Tools: `filesystem.write_text`, `email.create_draft` und `calendar.create_draft` erzeugen Pending Actions.
- O5 Confirmation Flow: `/actions/confirm` fuehrt freigegebene Runtime-Aktionen aus, `/actions/cancel` verwirft sie ohne Nebenwirkung.
- O6 Tray Daemon: optionaler Tray/Headless-Daemon mit `/tray/status`, Pause, Mic-Off und Open-JARVIS Steuerung.
- O6 Launcher: `START_JARVIS.bat --tray` startet den Tray-Daemon versteckt neben Backend und Frontend.
- O7 Memory Editor: `/memory/editor` liefert gespeicherte Sessions mit Nachrichten, Summen und Editor-Daten.
- O7 Memory Kontrolle: Sessions koennen umbenannt und einzelne Nachrichten gezielt vergessen werden.
- O7 UI: Speicherbanken zeigt eine echte Memory-Editor-Flaeche statt generischer Endpoint-Karten.
- O8 Multi-Step Plans: `/plans/run` fuehrt Tool-Plans sequenziell aus und stoppt bei Fehlern oder Freigabe-Gates.
- O8 Live-HUD: Chat-Stream sendet `plan_step` Events, die in der Antwortkarte als sichtbarer Planfortschritt erscheinen.
- O9 Proaktive Trigger: `/proactive/triggers` und `/proactive/trigger` fuer whitelisted HUD-Hinweise mit Quiet Hours und Rate Limit.
- O9 UI: Aufgaben & Automationen zeigt proaktive Trigger, letzte Hinweise und sichere Test-Ausloesung.
- Operator Benchmark Roadmap: Upgrade-Linie W1-W8 aus Vergleich mit lokalen AI-Assistant-/Operator-Projekten ergaenzt.
- AI Operator Briefing: neue Pflichtdatei fuer Coding-KIs mit Zielbild, Regeln, Benchmark-Impulsen und W1-W8 Umsetzungslinie.
- Operator Roadmap: Master Prompt fuer Python/FastAPI Coding-KIs fuer W1 Workspace Layer ergaenzt.
- Intensiv-Benchmark Roadmap: W9-W12 fuer Open-Loop Radar, Credential & Permission Vault, Context Assembly Engine und Entity Graph & Tags ergaenzt.
- AI Operator Briefing erweitert um Thoth, Remnic, Runcore, Cortask/Lindai, Omni, Khoj, Letta, Mem0 und Supermemory als konkrete Produktmuster.
- Neue verbindliche Operator-Regeln fuer Memory-Scopes, Context Bundles, Credential-Sicherheit, Workspace-Access-Level und proaktive Hinweise dokumentiert.
- Code-Reuse Prompt: `docs/CODE_REUSE_PROMPT.md` definiert, welche oeffentlichen Projekte als Code-Vorbild erlaubt sind, wo nur Konzepte uebernommen werden und welche Lizenzchecks Pflicht sind.
- Workspace Wiring Fix: Iron-Man-Chat sendet den aktiven Workspace an `/api/chat/stream`; Chat-Meta und Sessions speichern `workspace_id`.
- Memory Scope Fix: `memory_facts` erhalten `workspace_id`; W11 Context Assembly filtert Fakten jetzt passend zum aktiven Workspace.

### Changed

- Chat schreibt neue Turns zusaetzlich in die persistente Runtime-Datenbank.
- Frontend laedt, oeffnet und loescht Sessions ueber `/memory/...`.
- `/tools/registry` zeigt zusaetzlich das O2 ToolCall Envelope und die neuen Engine-Tools.
- Der Orb wechselt bei aktivem Ambient-Stub sichtbar in `listening`, ohne bereits eine Always-on-Wakeword-Engine zu starten.
- Memory Retrieval laeuft zunaechst im lokalen Keyword-Modus und bleibt damit ohne neue Runtime-Abhaengigkeit nutzbar.
- Moderne Write-Tools laufen nie direkt aus `/tools/run`, sondern erst nach expliziter Freigabe.
- Tray bleibt privacy-schonend default-off: kein Always-on-Audio, kein Roh-Audio, Mic-Off als Standardzustand.
- Memory bleibt inspizierbar: neue Editor-Aktionen veraendern nur lokale Conversation-Daten.
- Plan-Ausfuehrung bleibt begrenzt: maximal acht Schritte, High-Risk-Tools blockieren bis zur Freigabe.
- Proaktive Hinweise sind default-kontrolliert: nur erlaubte Trigger, keine automatische Aktion, jeder Hinweis landet im Audit.

## [B6.6.43] - 2026-05-08

### Added

- F5c Browser-TTS (PR #71): JARVIS-Antworten werden im Iron-Man-Layout vorgelesen, sobald die `streaming`-Flag der letzten `jarvis`-Message faellt.
- F5d edge-tts Neural Voice (PR #72): Browser SpeechSynthesis ist durch Microsoft Edge Azure Neural Voices ersetzt; Default `de-DE-KatjaNeural`, 17 deutsche Stimmen verfuegbar.
- Backend `services/edge_tts.py` mit Lazy-Verfuegbarkeitscheck, `synthesize_stream()`-Generator und `synthesize_full()`-Helper.
- Backend-Routen `POST /voice/tts` (StreamingResponse, audio/mpeg) und `GET /voice/tts/voices` (Liste der 17 dt. Stimmen).
- Frontend-Hook `useReplyTts` faehrt Audio-Element-Player; Mute-Toggle und Voice-Auswahl werden in LocalStorage (`jarvis.ttsMuted`, `jarvis.ttsVoice`) persistiert.
- TTS-Toggle-Button rechts oben in der Iron-Man-Shell mit Status `TTS OFF` / `TTS ON` / `TTS LIVE`.
- Audit-Log-Eintrag und 1.5-8s `speaking`-Pulse je TTS-Aufruf.

### Changed

- `backend/requirements.txt` ergaenzt um `edge-tts>=6.1.0`.
- AbortController stoppt laufende TTS-Requests, wenn die Message zwischendurch wechselt.
- Markdown-Stripping (Code-Bloecke, Headings, Listenmarker) bleibt erhalten und gilt jetzt fuer beide TTS-Pfade.

### Note

- edge-tts nutzt Microsofts kostenlosen Azure-Voice-Endpunkt — kein API-Key, kein Account, keine Einrichtung.
- Erste TTS-Anfrage nach Backend-Start dauert ~500ms (Connection-Setup), weitere Anfragen sind in der Regel unter 300ms First-Byte.

## [B6.6.42] - 2026-05-03

### Added

- F5b Orb-State-Sync (PR #68): WebSocket-Kanal `/ws/orb-state` liefert kurze Server-Pulse (`{state, duration_ms, reason}`).
- High-Risk-Audit-Eintraege publizieren einen 2.5s `error`-Pulse, erfolgreiche Whisper-Transkription publiziert einen 1.2s `speaking`-Pulse.
- Wake-Word-Hook `useWakeWord` als Stub mit LocalStorage-Toggle (Default OFF); reale Hotword-Engine bleibt fuer spaeter offen.
- F6 Modal-System (PR #69): Glasmorphism-Modale mit ESC- und Click-Outside-Handler, Stack-faehig.
- `ConversationStream` als persistente Bottom-Card im Iron-Man-Layout zeigt User- und Jarvis-Messages live; Klick oeffnet Voll-History als Modal.
- Page-Registry mappt Slash-Targets auf Pages: `/agents`, `/tools`, `/audit`, `/diag`, `/sap`, `/vde`, `/knowledge`, `/work`. `/settings` zeigt einen Stub-Modal mit Hinweis aufs klassische Layout.

### Changed

- IronManShell-Layout-Grid um eine `conv`-Reihe oberhalb des Eingabefelds erweitert.
- Server-Pulse haben Vorrang vor dem lokalen Orb-State-Override aus F5a.
- App.tsx reicht `messages` als `conversation`-Prop in IronManShell.

## [B6.6.41] - 2026-05-03

### Added

- F5a Whisper-STT lokal (PR #66): neuer Endpoint `POST /voice/whisper` akzeptiert WebM/Opus aus dem Browser und transkribiert lokal via `faster-whisper`.
- Backend `services/whisper_stt.py` mit Lazy-Load des `base`-Modells, Thread-Lock und robuster Optional-Dependency (503 wenn nicht installiert).
- Frontend `hooks/useWhisperRecorder.ts`: MediaRecorder mit Push-to-Talk auf rechter Strg-Taste, Permission-Check, State-Maschine.
- Mic-Status-Pille mittig oben in der Iron-Man-Shell (`MIC OFF` / `MIC LIVE` / `TRANSKRIBIERE` / `MIC BLOCKED` / `MIC FEHLER`).
- Orb-State wird waehrend Aufnahme automatisch auf `listening`, waehrend Transkription auf `thinking`, bei Mic-Fehler auf `error` gesetzt.

### Changed

- `backend/requirements.txt` ergaenzt um `faster-whisper>=1.1.0` und `av>=11.0.0`.

### Security

- Mikrofon bleibt OFF, bis der Nutzer die rechte Strg-Taste aktiv haelt; keine Daueraufnahme, keine Cloud-API.

## [B6.6.40] - 2026-05-03

### Added

- F4 Slash-Command-Palette (PR #65): Autocomplete-Dropdown mit Maus- und Tastatur-Steuerung (ArrowUp/Down, Tab/Enter, ESC).
- Acht neue Slash-Commands: `/agents`, `/tools`, `/audit`, `/diag`, `/settings`, `/vde`, `/knowledge`, `/work`.
- `frontend/src/hooks/useCommandHistory.ts` mit LocalStorage-Persistence (max 50 Eintraege) und Pfeil-Tasten-Navigation.
- `frontend/src/components/CommandPalette.tsx` als wiederverwendbare Dropdown-Komponente.

### Changed

- `frontend/src/components/IronManShell.tsx` verkabelt Palette und History; Strg+K-Fokus bleibt erhalten.
- `frontend/src/styles/iron-man.css` ergaenzt um Glasmorphism-Styles fuer die Palette.

## [B6.6.39] - 2026-05-03

### Added

- F3 HUD-Telemetrie via WebSocket (PR #64): zwei neue Kanaele `/ws/telemetry` (Broadcast alle 500ms) und `/ws/audit` (Snapshot + Live-Entries).
- `backend/services/realtime_bus.py` als leichtgewichtiges in-process pub/sub mit `asyncio.Queue` je Kanal und thread-sicherem `publish_sync`.
- `backend/routes/realtime.py` mit Background-Task im FastAPI `lifespan` der die Telemetrie-Frames broadcastet.
- Frontend-Hooks `useWebSocket`, `useTelemetry`, `useAuditStream` mit Reconnect (1s/2s/4s/8s exponential backoff).
- `frontend/src/components/IronManCorners.tsx` ersetzt die vier Eck-Stubs durch Live-Komponenten.

### Changed

- `backend/audit_log.log_action` publiziert jeden neuen Eintrag auf den `audit`-Kanal (best effort, audit-write bleibt robust bei Fanout-Fehlern).
- F-Roadmap-Dokument: `/ws/orb-state` ist auf F5 verschoben, weil der Orb-State ohne Voice-Logik keine sinnvolle Quelle hat.

## [B6.6.38] - 2026-05-03

### Added

- F2 Orb-Komponente: 5. State `error` mit roter Palette (PR #63).
- Iron-Man-Shell: Orb-Frame skaliert via `min(45vmin, 50vh, 720px)` mit Hochformat- und Mobile-Fallback.
- Demo-Page `OrbStatesDemo` aktivierbar via `?orb-demo=1`, zeigt alle 5 States mit Auto-Cycle.

### Changed

- `NeuralLog.tsx` und `TopBar.tsx` um den `error`-State erweitert (TypeScript-Erfordernis durch `Record<OrbState, ...>`).
- `frontend/src/styles/iron-man.css` Mobile-Fallback nutzt `vmin` statt `vw`.

## [B6.6.37] - 2026-05-03

### Added

- F1 Iron-Man-Shell-Skelett: neues Layout mit Orb zentriert, Input unten und vier HUD-Eck-Stubs (PR #55).
- Hook `useCommandBus` als zentraler Dispatcher fuer Text-, Voice- und Hotkey-Eingaben mit History und Slash-Parser.
- Hook `useLayoutMode` mit Switch zwischen `classic` und `iron-man` via URL-Query (`?iron=1`, `?classic=1`) und LocalStorage (`jarvis.layoutMode`).
- Stylesheet `frontend/src/styles/iron-man.css` mit CSS-Grid, Mobile-Fallback und Glasmorphism-Input-Frame.

### Changed

- `frontend/src/App.tsx` rendert das Iron-Man-Layout, sobald der Layout-Modus auf `iron-man` steht; das klassische Layout bleibt Default.
- Strg+K fokussiert das Iron-Man-Eingabefeld, ESC blurrt den Input. Voller Slash-Routing-Stack folgt in F4.

## [B6.6.36] - 2026-05-03

### Added

- `docs/FRONTEND_F_ROADMAP.md` als Master-Plan fuer den Iron-Man-Style-Frontend-Redesign in sechs Bloecken (F1 Foundation, F2 Orb, F3 HUD-WS, F4 Command, F5 Voice, F6 Modals).
- Mapping zwischen F-Bloecken und den frueheren Tracks A-E sowie der Living-UI-Vision dokumentiert.

### Changed

- `docs/FRONTEND_VISUAL_ROADMAP.md` und `docs/FRONTEND_LIVING_UI_VISION.md` mit Hinweis-Banner versehen, dass die F-Roadmap die neue verbindliche Quelle ist.
- Tabu-Liste der Visual-Roadmap explizit aktualisiert: Orb, `App.tsx`-SSE-Parser, sound-engine und Voice duerfen unter der F-Roadmap kontrolliert angefasst werden.

## [B6.6.35] - 2026-05-03

### Added

- `START_JARVIS` prueft beim Start automatisch auf neue GitHub Releases und installiert sie ueber `CHECK_GITHUB_UPDATE.ps1 -Apply -SkipIfSameVersion`, wenn `JARVIS_GITHUB_OWNER`, `JARVIS_GITHUB_REPO` und `JARVIS_GITHUB_TOKEN` gesetzt sind.
- Opt-out ueber `START_JARVIS.bat --skip-update`, Schalter `-SkipUpdate` oder Umgebungsvariable `JARVIS_SKIP_UPDATE=1`.
- Nach erfolgreichem Update beendet sich `START_JARVIS` mit Hinweis, damit der naechste Start sauber mit der neuen Version laeuft.

### Changed

- `START_JARVIS.bat` reicht `--skip-update` und `-SkipUpdate` an die PowerShell-Schicht durch.
- `scripts/dev/START_JARVIS.ps1` und `scripts/dev/START_JARVIS.core.ps1` akzeptieren den neuen `-SkipUpdate` Switch.

### Security

- Bei fehlenden GitHub-Env-Variablen oder Netzfehlern startet JARVIS weiterhin lokal; das Update wird nur uebersprungen, nicht erzwungen.

## [B6.6.34] - 2026-05-03

### Added

- Living UI Vision Dokument unter `docs/FRONTEND_LIVING_UI_VISION.md` (PR #51 gemergt).
- Beschreibt Heartbeat-System, Cursor- und Daten-Reaktivitaet, Sound x Visual, raeumliche Tiefe, Persoenlichkeit, Time-of-Day und Spatial Audio als 9 DO-Prinzipien.
- Definiert 10 LU-Tracks (LU-1 bis LU-10) von risikoarm bis invasiv, eine Tabu-Liste (Orb, SSE-Parser, Sound) und ein Performance-Budget (60 FPS, prefers-reduced-motion).
- Dient als wiederverwendbarer Implementierungsprompt fuer kommende Frontend-Iterationen, beginnend mit LU-1 (Heartbeat-System).

## [B6.6.33] - 2026-05-02

### Changed

- Backup, Restore und Diagnose-Paket Logik aus `backend/services/_runtime.py` in `backend/services/runtime_packages.py` ausgelagert.
- Bestehende Backup- und Diagnose-Routen bleiben kompatibel und delegieren weiter ueber die bekannten Runtime-Funktionen.

## [B6.6.32] - 2026-05-02

### Added

- Real Assist Roadmap unter `docs/real-assist-roadmap.md` dokumentiert.

### Changed

- Root Skripte auf sechs sichtbare Batch Einstiegspunkte reduziert: `INSTALL_JARVIS.bat`, `START_JARVIS.bat`, `UPDATE_JARVIS.bat`, `UNINSTALL_JARVIS.bat`, `DIAGNOSE.bat` und `REPAIR.bat`.
- Operative PowerShell Skripte nach `scripts/install`, `scripts/maintenance` und `scripts/dev` migriert.
- PowerShell Wrapper nutzen nun explizite `-Root` beziehungsweise `-SourceRoot` Parameter, damit verschobene Skripte den Projekt Root sauber aufloesen.
- README auf die neue Skriptstruktur und die aktuellen Betriebsbefehle aktualisiert.
- Sammel-Todos und veraltete Frontend/Stack-Migration PRs wurden abgeschlossen oder archiviert.

### Removed

- Doppelte und sekundaere Root Batch Wrapper aus dem Root entfernt.
- `REPAIR_JARVIS.bat` entfernt, weil `REPAIR.bat` denselben Einstieg mit besserer Nutzerfuehrung abdeckt.

### Security

- Schlanker Root reduziert versehentliche Nutzung alter oder doppelter Wartungsskripte.

## [B6.6.31] - 2026-05-02

### Changed

- Dependabot PR #11 gemergt.
- Frontend Dependency `three` von `0.160.1` auf `0.184.0` aktualisiert.
- Frontend Dependency `@types/three` von `0.160.0` auf `0.184.0` aktualisiert.
- CI fuer PR #11 war vor dem Merge gruen: TypeScript Check, Frontend Build, Python Tests und Python Lint.

## [B6.6.30] - 2026-05-02

### Added

- `frontend/package-lock.json` wird jetzt versioniert, damit Frontend Dependencies reproduzierbar installiert werden.

### Changed

- `FIRST_SETUP.ps1` nutzt bei vorhandenem Lockfile `npm ci` und faellt nur ohne Lockfile auf `npm install` zurueck.
- Frontend Paketmetadaten auf B6.6.30 aktualisiert.

## [B6.6.29] - 2026-05-02

### Changed

- Installer Selbstpruefung startet das Backend jetzt wie der normale Launcher mit `python -m uvicorn main:app`.
- Installer Selbstpruefung prueft zusaetzlich `/health` statt nur den TCP Port.
- Release Packager unterscheidet jetzt Root Runtime Ordner von Quellcode Ordnern.

### Fixed

- `frontend/src/features/runtime` wird nicht mehr versehentlich aus Release ZIPs entfernt.
- Der echte Installer Test aus einem frischen Release ZIP laeuft mit Setup, Frontend Build, Backend Start und Health Check durch.
- Port 8000 wird im Installer nicht mehr stillschweigend als Erfolg akzeptiert, wenn bereits ein alter Prozess laeuft.

## [B6.6.28] - 2026-05-02

### Changed

- CI installiert fuer Python Tests jetzt das Projekt mit Dev Abhaengigkeiten.
- Python Lint Jobs pruefen den paketierten Kern `jarvis` und die Tests statt alten Legacy Backend Code.
- Tests wurden mit Black formatiert und Ruff bereinigt.

### Fixed

- CI Testlauf findet FastAPI, PyYAML und pytest-asyncio nun korrekt.
- Pytest Asyncio Loop Scope ist explizit gesetzt, damit keine Warnung mehr ausgegeben wird.

## [B6.6.27] - 2026-05-02

### Changed

- GitHub Actions Workflows bereiten JavaScript Actions auf Node 24 vor.
- CI und Release Frontend Jobs nutzen jetzt Node.js 24.

### Fixed

- Die GitHub Release Warnung zur kommenden Node.js 20 Abschaltung wurde vorgezogen entschärft.
- Projektstatus markiert den echten Release ZIP Workflow nach erfolgreichem Tag Release als erledigt.

## [B6.6.26] - 2026-05-02

### Added

- Release ZIP Packager `scripts/maintenance/build-release-zip.ps1` ergaenzt.
- Dokumentation `docs/release-zip-workflow.md` fuer lokalen Release Test und GitHub Tag Release ergaenzt.
- Release Manifest mit Dateien, SHA256 und Paketmetadaten wird beim Build erzeugt.

### Changed

- GitHub Release Workflow nutzt jetzt denselben Release Packager wie der lokale Testlauf.
- Release Upload haengt ZIP, SHA256 Datei und Manifest an.

### Fixed

- Release ZIP schliesst verschachtelte Entwicklungsordner wie `frontend/node_modules`, `.venv`, Laufzeitdaten und private Konfigurationen robust aus.
- Lokaler Release Packager funktioniert auch mit Windows PowerShell 5 ohne `GetRelativePath`.

## [B6.6.25] - 2026-05-02

### Added

- Das echte FastAPI Backend liefert jetzt `GET /automation/audit` und `POST /automation/audit`.
- Vorbereitete, bestaetigte, verworfene und ausgefuehrte Legacy Actions schreiben Automation Audit Eintraege.
- Die Sicherheitszentrale erhaelt wieder eine flache `actions` Liste mit Legacy Actions und UseJARVIS Authority Gate Eintraegen.

### Fixed

- Der sichtbare Automation Cluster griff auf `/automation/audit` zu, der bisher nur in der kleinen `jarvis/api` App vorhanden war.
- Automation Audit Daten aus Legacy Audit Log und UseJARVIS Runtime Audit werden fuer das Frontend vereinheitlicht.

## [B6.6.24] - 2026-05-02

### Added

- Aufgaben und Automationen sind im Frontend jetzt als Automation Cluster sichtbar.
- Organizer Panel lädt zusätzlich die letzten Einträge aus `/automation/audit`.
- Audit Log zeigt Task, Status, Risiko, Quelle, Ziel und Ergebnis direkt im HUD.
- Dashboard Cluster verlinken den Audit Endpunkt in Start, Diagnose, JARVIS Runtime, Sicherheitszentrale und API Konsole.

### Changed

- `frontend/package.json` Metadaten auf B6.6.24 und den aktuellen Local First HUD Stand angepasst.
- Aufgaben und Automationen wurden von reiner Organizer Ansicht zu einem zusammenhängenden Cluster für Tasks, Notes, Reminder und Audit erweitert.

### Fixed

- Der neue Backend Endpunkt `/automation/audit` war im Frontend noch nicht sichtbar und ist jetzt im Dashboard eingebunden.

## [B6.6.23] - 2026-05-01

### Added

- Chat Mikrofon Button nutzt jetzt Browser Speech Recognition als echtes Push-to-Talk.
- Voice Statuszeile zeigt Live Status, erkannte Transkripte und Browser-Unterstuetzung direkt am Chat-Eingabefeld.
- Transkripte werden an `/voice/transcript` gespeichert und erst danach bewusst an den Chat uebergeben.
- Optionale Browser TTS Ausgabe fuer JARVIS Antworten nutzt vorhandene Voice Settings, wenn `auto_speak` aktiviert ist.

### Changed

- Mikrofon bleibt weiterhin standardmaessig aus und wird nur per gedruecktem Button gestartet.

## [B6.6.22] - 2026-05-01

### Added

- LifeOS Briefing um Decision Layer, Private Projects, Energy Profile, Finance Radar, Memory Layer und Automation Layer erweitert.
- `config/lifeos.example.json` enthaelt jetzt lokale Beispielschemata fuer die restlichen LifeOS Roadmap Module.
- LifeOS Panel zeigt die neuen Roadmap Module als kompakte Karten im bestehenden HUD Stil.

### Changed

- `docs/lifeos-roadmap.md` markiert Learning Coach als erledigt und mehrere Local-First Module als vorbereitet.

## Hinweise

Aeltere Eintraege bleiben im Git Verlauf erhalten. Neue Eintraege sollen diese Gruppen nutzen:

```text
Added
Changed
Deprecated
Removed
Fixed
Security
```
