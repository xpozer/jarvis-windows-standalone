# JARVIS Projektstatus

Diese Datei zeigt den aktuellen Stand des Projekts auf einen Blick. Sie ergänzt den Changelog.

Der Changelog dokumentiert, was versioniert geändert wurde. Diese Datei zeigt zusätzlich, was noch offen ist und was als Nächstes sinnvoll ist.

## Verbindliche Pflege Regel

Bei jedem größeren Schritt im Projekt müssen zwei Dateien geprüft und bei Bedarf aktualisiert werden:

```text
CHANGELOG.md
PROJECT_STATUS.md
```

Diese Regel gilt für neue Features, Fixes, UI Änderungen, Installer Änderungen, Dokumentation, Release Vorbereitungen und größere Dependency Updates.

Kurzregel:

```text
Changelog = was wurde versioniert geändert
PROJECT_STATUS = was ist erledigt, was ist offen, was kommt als Nächstes
```

Kein größerer Projektstand gilt als sauber abgeschlossen, wenn `PROJECT_STATUS.md` nicht geprüft wurde.

## Aktueller Stand

| Bereich | Status | Hinweis |
|---|---|---|
| Repository Basis | erledigt | Projektstruktur, README, Changelog, Contribution Regeln und Security Hinweise vorhanden |
| Root Hygiene | erledigt | PR #40 ist gemergt; Root ist auf sechs Batch Einstiegspunkte reduziert, PowerShell Logik liegt unter `scripts/` |
| Launcher | erledigt | Startseite mit Global Overview, ULTRON Grid, LifeOS und DiagCenter Einstieg vorhanden |
| Global Overview | erledigt | Stabile Weltkarten Ansicht als lokaler HUD Prototyp vorhanden |
| ULTRON Grid | erledigt | JARVIS und ULTRON Command Grid mit Modus Umschaltung vorhanden |
| LifeOS Command Center | erledigt | Erste sichtbare LifeOS Oberfläche vorhanden |
| LifeOS lokale Daten | erledigt | Beispielkonfiguration vorhanden und LifeOS kann lokale JSON Werte laden |
| LifeOS Daily Briefing | erledigt | LifeOS erzeugt eine erste Tageslage aus Prioritäten, offenen Schleifen, Energie, Fokuszeit und Work Radar |
| LifeOS Roadmap Module | erledigt | Learning, Decision, Projects, Energy, Finance, Memory und Automation sind local-first im Briefing und UI sichtbar |
| LifeOS private Config | erledigt | `config/lifeos.json` wird bevorzugt geladen und über `.gitignore` aus dem Repository gehalten |
| LifeOS Roadmap | erledigt | Ausgearbeitete Upgrade Roadmap liegt unter `docs/lifeos-roadmap.md` |
| LifeOS persönliche Vorlage | erledigt | Skript und Anleitung zum Erzeugen der privaten `config/lifeos.json` vorhanden |
| JARVIS Sound Layer | erledigt | Lokaler Web Audio Sound Layer vorhanden. Re Unlock nach Reload ist vorbereitet |
| Voice / Push to Talk | erledigt | Chat Mikrofon nutzt Browser Speech Recognition bewusst per gedruecktem Button, keine Daueraufnahme |
| Automation Audit Log | erledigt | Echtes Backend liefert `/automation/audit`; vorbereiten, bestaetigen, verwerfen und ausfuehren von Aktionen wird protokolliert |
| Installer Readiness Check | erledigt | Nicht destruktiver Vorab Check für Installer Voraussetzungen vorhanden |
| Backend Health Check | erledigt | Startskript prüft Port 8000 und `/health`, bevor JARVIS als bereit gilt |
| DiagCenter Backend | erledigt | Zentraler Sammel Endpunkt `/diagnostic/center` bündelt Health, Self Check, Dependencies, Ports, Logs und Runtime Status |
| DiagCenter Frontend | erledigt | Lokale HUD Seite `frontend/public/jarvis-diagcenter.html` zeigt Checks, Sections und Raw JSON |
| Dashboard Themes | erledigt | JARVIS, MATRIX und ULTRON sind als eigene Global Themes Seite und direkt unter Optionen / Updates im React Dashboard eingebunden |
| Installer | erledigt | Frischer Release ZIP Test laeuft mit Setup, Frontend Build, Backend Start und Health Check durch |
| Release ZIP Packager | erledigt | Runtime Quellcode wird korrekt gepackt; lokale Runtime Daten bleiben ausgeschlossen |
| Frontend Dependencies | erledigt | Dependabot PR #11 wurde gemergt; `three` und `@types/three` stehen auf `0.184.0` |
| Backend Integration | erledigt | Backend Health, DiagCenter, Automation Audit und CLI Smoke Checks sind angebunden |
| Living UI Vision | erledigt | Vision-Dokument `docs/FRONTEND_LIVING_UI_VISION.md` mit DO/DONT-Prinzipien und LU-Tracks; PR #51 in `main` gemergt |
| Frontend F10 Piper-Fallback | erledigt | Engine-Picker edge ↔ piper; Piper soft-optional, Modell-Auto-Download via HuggingFace; `/voice/tts` akzeptiert `engine`-Field |
| Frontend F8 Sentence-Stream | erledigt | TTS startet satzweise (`. ! ?`) parallel zur LLM-Antwort; AbortController bei Mid-Stream-Wechsel; spuerbar schnellerer Voice-Loop |
| Frontend F7 Settings-Modal | erledigt | `/settings` mit Voice-Picker (17 Neural-Voices), Tempo, Tonhoehe, Test-Button; F11 .gitignore-Whitelist fuer `frontend/src/data/` |
| Frontend F5d Neural-TTS | erledigt | edge-tts Azure Neural Voices; Default `de-DE-KatjaNeural`; `POST /voice/tts` streamt MP3; LocalStorage-persistierte Stimm-Auswahl |
| Frontend F5c Voice-Out | erledigt | TTS-Hook lesen JARVIS-Antworten vor; Mute-Toggle in der Iron-Man-Shell; durch F5d (edge-tts) abgeloest |
| Frontend F6 Modals | erledigt | Glasmorphism-Modale (ESC, Click-Outside, Stack); Slash-Routing fuer 8 Pages; ConversationStream zeigt Antworten live |
| Frontend F5b Orb-Sync | erledigt | `/ws/orb-state` mit Pulse-Channel; High-Risk-Audit und Whisper-Transcript triggern Server-Pulse |
| Frontend F5a Voice | erledigt | Whisper-STT lokal via `faster-whisper` (Modell `base`, lazy); Push-to-Talk auf rechter Strg; Mic-Pille und Orb-State synchron |
| Frontend F4 Slash | erledigt | Autocomplete-Dropdown plus LocalStorage-History; acht neue Commands; ESC/Tab/Enter/Pfeile verkabelt |
| Frontend F3 HUD-WS | erledigt | `/ws/telemetry` (500ms) und `/ws/audit` mit Reconnect; vier Iron-Man-Ecken zeigen Live-Daten |
| Frontend F2 Orb | erledigt | 5. State `error`, Sizing 45vmin/50vh, Demo-Page `?orb-demo=1` |
| Frontend F1 Shell | erledigt | Iron-Man-Skelett opt-in via `?iron=1`; Default bleibt classic bis F6 abgeschlossen ist |
| Frontend F-Roadmap | erledigt | Master-Plan unter `docs/FRONTEND_F_ROADMAP.md`; F1-F6 sind die neuen verbindlichen Bloecke fuer den Iron-Man-Style-Redesign |
| Auto-Update Launcher | erledigt | `START_JARVIS` prueft GitHub Releases vor dem Start; Skip ueber `--skip-update`, `-SkipUpdate` oder `JARVIS_SKIP_UPDATE=1` |
| Operator Roadmap W1-W16 | erledigt | W1 Workspace, W2 Runbook Runner, W3 Desktop Observe, W4 Skill Manager, W5 Memory Explainability, W6 Voice Plan Control, W7 Remote/LAN Guard, W8 Desktop Control, W9 Open-Loop Radar, W10 Vault, W11 Context Assembly, W12 Entity Graph, W13 Operator Feedback, W14 Run Timeline, W15 Recovery und W16 Templates sind umgesetzt |
| Real Assist Quick Capture | in Arbeit | Ca. 95% von Block 1 fertig und ca. 19% der gesamten Real Assist Roadmap: lokale Klassifikation, SQLite Speicherung, Popup Workflow, CLI Status, optionaler Hotkey Startpfad, Voice Opt-in Transkription, sichtbares Voice Feedback, Reklassifikation, Status-Feedback, Review Queue und Smoke Check |
| O1 Session Memory MVP | erledigt | Chat-Sessions werden in SQLite persistiert; `/memory/sessions`, `/memory/session/{id}` und Delete sind angebunden |
| O2 Tool Engine MVP | erledigt | Provider-neutrale Read-only Tool-Engine fuer `filesystem.list_dir`, `filesystem.read_text` und `diagnostics.run_check`; `/tools/run` und Audit sind angebunden |
| O3 Ambient Frontend | erledigt | Ambient Listening ist default OFF, in Settings schaltbar, im HUD sichtbar und per Kill-Switch sofort deaktivierbar |
| O4 Memory Search | erledigt | `/memory/search?q=` findet relevante Conversation-Messages lokal; Chat injiziert Treffer als frueheren Gespraechskontext |
| O5 Approval Write Tools | erledigt | Moderne HIGH-Tools erzeugen Pending Actions; Confirm fuehrt `filesystem.write_text`, `email.create_draft` und `calendar.create_draft` kontrolliert aus |
| O6 Tray Daemon | erledigt | Optionaler Tray/Headless-Daemon mit `/tray/status`, Pause, Mic-Off, Open-JARVIS und Launcher-Schalter `--tray` |
| O7 Memory Editor | erledigt | Speicherbanken zeigt gespeicherte Sessions, Nachrichten, Suche, Umbenennen und gezieltes Vergessen einzelner Nachrichten |
| O8 Multi-Step Plans | erledigt | `/plans/run` fuehrt Tool-Schritte mit Status aus; Chat zeigt `plan_step` Events live in der Antwortkarte |
| O9 Proaktive Trigger | erledigt | Whitelisted Trigger mit Quiet Hours, Rate Limit, Audit und UI-Testflaeche unter Aufgaben & Automationen |
| W1 Workspace Wiring | erledigt | Iron-Man-Chat sendet `workspace_id`; Chat-Meta, Sessions und Memory-Fakten bleiben workspace-scoped |
| W11 Context Assembly | erledigt | Strukturierter Kontextblock filtert Workspace, Memory-Fakten und Conversation-Treffer passend zum aktiven Workspace |
| W12 Entity Graph & Tags | erledigt | Entities fuer Projekte, Dateien und offene Punkte; Suche, Rebuild, Forget-Preview und Memory-Editor-Korrektur |
| W13 Operator-Action Feedback | erledigt | `/operator/feedback` buendelt Kontext, Entities, Freigaben, offene Schleifen und Audit-Fehler; Iron-Man Chat zeigt Trace-Chips |
| W14 Agent Run Timeline | erledigt | `/operator/runs` speichert Run-Events; Plan/Runbook Engine schreiben Timeline; Trace-Chips oeffnen Timeline-Modal |
| W15 Run Recovery & Resume | erledigt | Retry, Resume, Abort und Report fuer Operator Runs; Timeline-Modal zeigt passende Recovery Buttons |
| W16 Operator Run Templates | erledigt | Templates fuer wiederkehrende Operator-Plaene; Versionierung, Aktivstatus, Risiko, Start ueber Plan Engine und Timeline |
| W1 Workspace Layer | erledigt | PR #86: Workspaces, DB-Migration, workspace_id in Chat/Memory |
| W11 Context Assembly Engine | erledigt | PR #87: Context Bundle vor Antworten und Tool-Plaenen |
| W2 Runbook Runner | erledigt | Runbooks speichern, laden, ausführen, retry/skip/abort, Report-Export |
| W3 Desktop Observe | erledigt | Fensterliste, aktives Fenster, Bildschirmmetadaten; read-only, kein Click/Type |
| W4 Skill Manager | erledigt | Skills aktivieren/deaktivieren, Risk-Level, Trigger-Test, Reload-UI |
| Backend Struktur | in Arbeit | Erster Monolith-Schnitt erledigt: Backup, Restore und Diagnose-Paket liegen in `backend/services/runtime_packages.py` |
| Tests und CI | erledigt | CI nutzt Node.js 24, Frontend Lockfile ist versioniert, Ruff/Black/Pytest sind gruen |

## Erledigte Updates

### B6.7.0

**Major-Bump:** JARVIS wechselt von Voice-Chat zu Operator-System. Memory + Tools + Ambient sind erstmalig zusammen verfuegbar.

- F7 Settings-Modal gemergt (PR #73): Voice-Picker, Tempo/Tonhoehe, Test-Button; F11 .gitignore-Whitelist fuer `frontend/src/data/`.
- F8 Sentence-Streaming TTS gemergt (PR #74): satzweises Vorlesen parallel zum LLM-Stream; AbortController bei Wechsel.
- F10 Piper Offline-Fallback gemergt (PR #75): Engine-Picker edge↔piper, Modell-Auto-Download, soft-optional Pip-Dep.
- Operator Roadmap als naechste Entwicklungsphase dokumentiert.
- O1 Session Memory MVP als naechster sinnvoller Einstieg festgelegt.
- Reihenfolge fixiert: Memory zuerst, dann Tool-Safety, dann Ambient Mode.
- O1 Session Memory MVP umgesetzt: SQLite-Store, Memory-API, History-Injektion und Frontend-Session-Anbindung.
- O2 Tool Engine MVP umgesetzt: ToolCall Envelope, Read-only Engine-Tools, `/tools/run`-Anbindung und Audit-Eintraege.
- O3 Ambient Frontend umgesetzt: sichtbarer MIC-LIVE-Modus, Settings-Toggle, Kill-Switch, Orb-Listening-State und Audit-Logging.
- O4 Memory Search umgesetzt: lokale Conversation-Suche, `/memory/search` Endpoint und Retrieval-Kontext im Chat-Prompt.
- O5 Approval Write Tools umgesetzt: Pending Actions fuer moderne Write-Tools, Confirm-Ausfuehrung, Reject ohne Nebenwirkung.
- O6 Tray Daemon umgesetzt: `/tray/status`, Pause, Mic-Off, Headless-Fallback und optionaler Launcher-Start per `--tray`.
- O7 Memory Editor umgesetzt: `/memory/editor`, Session-Rename, Message-Delete und Speicherbanken-UI.
- O8 Multi-Step Plans umgesetzt: sequenzielle Plan-Engine, Approval-Block, Fehlerstopp, Max-Step-Limit und Chat-HUD-Schritte.
- O9 Proaktive Trigger umgesetzt: Trigger-Registry, manuelle Ausloesung, Quiet Hours, Rate Limit, Audit und UI-Kontrolle.

### B6.6.43

- F5c Browser-TTS und F5d edge-tts Neural Voice gemergt (PR #71 und #72).
- JARVIS spricht im Iron-Man-Layout mit `de-DE-KatjaNeural` (Microsoft Azure Neural Voice, kostenlos, kein API-Key).
- Backend: `services/edge_tts.py` mit Lazy-Check; Routen `POST /voice/tts` (StreamingResponse audio/mpeg) und `GET /voice/tts/voices`.
- Frontend: `useReplyTts` rewritten auf Audio-Element-Player; AbortController bricht laufende Requests sauber ab.
- Stimm-Auswahl persistiert in LocalStorage (`jarvis.ttsVoice`); 17 deutsche Stimmen verfuegbar (Conrad, Ralf, Amala, Maja, ...).
- Iron-Man-UI ist damit funktional komplett (F1-F6 plus F5c/F5d). Naechste Nice-to-haves: Sentence-Streaming-Optimierung, Wake-Word-Engine, Settings-Modal, .gitignore-Cleanup fuer `frontend/src/data/`.

### B6.6.42

- F5b Orb-State-Sync und F6 Modal-System gemergt (PR #68 und #69).
- Neuer WebSocket-Kanal `/ws/orb-state` mit Server-Pulse fuer High-Risk-Audit und Voice-Transcript.
- Glasmorphism-Modale mit ESC und Click-Outside; Slash-Routing fuer acht Pages aktiv.
- ConversationStream loest die "keine Antwort sichtbar"-Luecke aus F5; Antworten streamen live oberhalb des Eingabefelds.
- Wake-Word-Stub und LocalStorage-Toggle vorbereitet; reale Engine bleibt fuer spaeter offen.

### B6.6.41

- F5a Whisper-STT lokal gemergt (PR #66).
- `services/whisper_stt.py` mit Lazy-Load des `base`-Modells; `routes/voice.py` ergaenzt um `POST /voice/whisper`.
- Frontend `useWhisperRecorder` mit Push-to-Talk auf rechter Strg-Taste; Mic-Pille mittig oben; Orb-State wechselt automatisch.
- F5b (Orb-State via WebSocket plus Wake-Word-Stub) folgt im naechsten PR.

### B6.6.40

- F4 Slash-Command-Palette gemergt (PR #65).
- Acht neue Slash-Commands (`/agents`, `/tools`, `/audit`, `/diag`, `/settings`, `/vde`, `/knowledge`, `/work`).
- Persistent History via `useCommandHistory` mit LocalStorage und Pfeil-Tasten-Navigation.
- Modal-Anzeige der angesteuerten Pages bleibt offen — ist Kernaufgabe von F6.

### B6.6.39

- F3 HUD-Telemetrie via WebSocket gemergt (PR #64).
- Backend: `realtime_bus.py` (pub/sub) und `routes/realtime.py` mit `/ws/telemetry` und `/ws/audit`; Telemetrie-Loop laeuft als Background-Task im FastAPI lifespan.
- Frontend: generischer `useWebSocket`-Hook plus `useTelemetry` und `useAuditStream`; vier Iron-Man-Ecken zeigen CPU/RAM/Latenz, Netz/Zeit, Audit-Stream und Tools/Risk.
- Anpassung gegen F-Roadmap: `/ws/orb-state` ist auf F5 verschoben (ohne Voice keine Quelle).

### B6.6.38

- F2 Orb-Komponente gemergt (PR #63).
- 5. State `error` mit roter Palette ergaenzt; `NEURAL_CONTENT` um den Eintrag erweitert.
- Iron-Man-Frame nutzt `min(45vmin, 50vh, 720px)` mit Hochformat-Fallback (60vh) und Mobile-Fallback (78vmin).
- Demo-Page `OrbStatesDemo` aktivierbar via `?orb-demo=1` mit Auto-Cycle durch alle 5 States.
- DPR-Handling im Three.js-Renderer geprueft: bereits via `renderer.setPixelRatio(window.devicePixelRatio)` vorhanden.

### B6.6.37

- F1 Iron-Man-Shell-Skelett gemergt (PR #55).
- `useCommandBus` und `useLayoutMode` Hooks neu, vier HUD-Eck-Stubs vorbereitet fuer F3.
- Default-Layout bleibt `classic`; Iron-Man via `?iron=1` oder LocalStorage. Default-Flip erst nach F6.

### B6.6.36

- `docs/FRONTEND_F_ROADMAP.md` als Single Source of Truth fuer den Frontend-Redesign veroeffentlicht.
- Bloecke F1 bis F6 mit Akzeptanzkriterien, Branch-Naming und Tabu-Update definiert.
- Aeltere Roadmap-Dokumente mit Supersede-Banner versehen.

### B6.6.35

- `START_JARVIS` ruft `CHECK_GITHUB_UPDATE.ps1 -Apply -SkipIfSameVersion` vor dem Start auf.
- Auto-Update ist Default; Opt-out via `--skip-update`, `-SkipUpdate` oder `JARVIS_SKIP_UPDATE=1`.
- Fehlende GitHub-Env-Variablen oder Netzfehler fuehren nicht zum Abbruch, sondern zu einer Warnung im Log.

### B6.6.34

- PR #51 (Living UI Vision) wurde in `main` gemergt.
- Neues Vision-Dokument `docs/FRONTEND_LIVING_UI_VISION.md` mit 9 DO-Prinzipien, 10 DON'T-Regeln und 10 LU-Tracks.
- Performance-Budget (60 FPS, prefers-reduced-motion) und Tabu-Liste sind verbindlich fuer kuenftige Frontend-Tracks.
- Naechster vorgeschlagener Einstieg: LU-1 (Heartbeat-System), risikoarm, ~3h Aufwand.

### B6.6.33

- Backup, Restore und Diagnose-Paket Logik aus `backend/services/_runtime.py` herausgezogen.
- Neue Datei `backend/services/runtime_packages.py` kapselt lokale ZIP-Pakete.
- Bestehende Runtime-Funktionsnamen bleiben als Kompatibilitaetsschicht erhalten.

### B6.6.32

- Root Batch Einstiegspunkte auf sechs sichtbare Dateien reduziert.
- Sekundaere Batch Wrapper nach `scripts/install`, `scripts/maintenance` und `scripts/dev` verschoben.
- Operative PowerShell Logik aus dem Root nach `scripts/` migriert.
- Neue Wrapper geben `-Root` beziehungsweise `-SourceRoot` explizit weiter.
- `JARVIS_INSTALL_CONFIG.json` nach `scripts/install` verschoben.
- README auf die neue Skriptstruktur aktualisiert.
- PR #40 wurde mit aktuellem `main` synchronisiert und gemergt.
- Real Assist Roadmap wurde unter `docs/real-assist-roadmap.md` verankert.
- Veraltete Frontend/Stack-Migration PRs #44 und #45 wurden geschlossen, damit die neue UI aus #46 erhalten bleibt.
- Alte Sammel-Todos wurden geschlossen oder in dokumentierte Roadmap-/Backlog-Abschnitte ueberfuehrt.

### B6.6.31

- Dependabot PR #11 wurde per Squash gemergt.
- `three` wurde im Frontend auf `0.184.0` aktualisiert.
- `@types/three` wurde im Frontend auf `0.184.0` aktualisiert.
- Vor dem Merge war CI gruen: TypeScript Check, Frontend Build, Python Tests und Python Lint.

### B6.6.30

- `frontend/package-lock.json` ist jetzt Teil des Repositorys.
- `FIRST_SETUP.ps1` nutzt mit Lockfile `npm ci` fuer reproduzierbare Frontend Installationen.
- Frontend Paketmetadaten wurden auf B6.6.30 aktualisiert.

### B6.6.29

- Release Packager schliesst Root Runtime Daten aus, aber behaelt Quellcode unter `frontend/src/features/runtime`.
- Installer Selbstpruefung startet Backend mit Uvicorn und prueft `/health`.
- Echter Installer Endanwender Test aus frischem Release ZIP wurde erfolgreich lokal ausgefuehrt.
- Der alte Release `B6.6.26` ist als Installationspaket ueberholt; neuer Release Tag folgt nach diesem Fix.

## Abgeschlossene Todos

| Thema | Abschluss |
|---|---|
| Root Cleanup PR #40 | Gemergt in `main` |
| Stack Migration PR #43/#44 | Geschlossen, weil neue UI aus #46 Vorrang hat |
| Addon Visibility PR #45 | Geschlossen, weil UI nach #46 neu bewertet werden muss |
| Real Assist Roadmap Issue #42 | Dokumentiert in `docs/real-assist-roadmap.md` |
| Frontend Cleanup Issue #41 | Geschlossen als veraltet nach UI Overhaul #46 |
| Alte Architektur-Issues #16-#22 | Geschlossen als archivierter Backlog, Wiederaufnahme nur mit konkretem Branch |
| Living UI Vision PR #51 | Gemergt in `main` |

## Offene Updates und Todos

| Thema | Naechster Schritt |
|---|---|
| Real Assist Quick Capture | Manuellen Windows Smoke Test fuer `jarvis quickcapture --hotkey` ausfuehren; danach Block 1 finalisieren oder Block 2 Meeting Briefing starten |

## Roadmap Dokumente

| Datei | Zweck |
|---|---|
| `docs/lifeos-roadmap.md` | Ausgearbeitete LifeOS Upgrade Roadmap mit Modulen, Nutzen, Umsetzung und Akzeptanzkriterien |
| `docs/lifeos-global-upgrade.md` | Grundkonzept des LifeOS Global Upgrade |
| `docs/lifeos-private-config.md` | Anleitung für die private lokale LifeOS Konfiguration |
| `docs/installer-readiness.md` | Anleitung für den nicht destruktiven Installer Vorab Check |
| `docs/backend-health-check.md` | Anleitung zum Backend Health Check beim Start |
| `docs/diagcenter.md` | Anleitung zum zentralen DiagCenter Sammel Endpunkt |
| `docs/tidy-root-migration-notes.md` | Notizen zur Root Hygiene Migration und zur Wrapper Entscheidung |
| `docs/real-assist-roadmap.md` | Archivierte Real Assist Produktlinie mit Privacy Regeln und Testplan |
| `docs/FRONTEND_LIVING_UI_VISION.md` | Living UI Vision mit Leitsatz, DO/DONT-Prinzipien, 10 LU-Tracks, Tabu-Liste und Performance-Budget fuer Frontend-Iterationen |
| `docs/FRONTEND_F_ROADMAP.md` | Master-Plan fuer den Frontend-Redesign in sechs Bloecken (F1-F6) mit Akzeptanzkriterien und Mapping zu den frueheren Tracks |
| `docs/AI_OPERATOR_BRIEFING.md` | Pflicht-Briefing fuer Coding-KIs vor Arbeit an der Operator Roadmap; enthaelt Benchmark-Regeln, Sicherheitsgrenzen und W1-W12 Richtung |
| `docs/OPERATOR_ROADMAP.md` | Operator-Phase O1-O9 plus Benchmark-Upgrades W1-W12 und Master Prompt fuer Python/FastAPI Coding-KIs |
| `docs/CODE_REUSE_PROMPT.md` | Lizenzsicherer Prompt fuer Code-/Konzept-Uebernahme aus Remnic, Supermemory, Mem0, Letta, Khoj, Thoth, Runcore und AnythingLLM |
| `CHANGELOG.md` | Versionierte Änderungen |
| `PROJECT_STATUS.md` | Projektstand, offene Todos, Risiken und nächster sinnvoller Schritt |

## Risiken

| Risiko | Einschätzung | Empfehlung |
|---|---|---|
| Installer Fehler bei Endanwendern | reduziert | Readiness Check, Health Check und Root Wrapper sind vorhanden; frischer Windows Smoke Test bleibt sinnvoll |
| Browser Autoplay blockiert Sound nach Reload | reduziert | Re Unlock ist vorbereitet, muss lokal im Browser getestet werden |
| Dependabot Major Updates | hoch | React, TypeScript, Vite und Actions Major Updates nicht blind mergen |
| Private Daten im Repo | reduziert | `config/lifeos.json` ist ignoriert, trotzdem vor Commits prüfen |
| Roadmap wird zu groß ohne Umsetzung | reduziert | Sammel-Todos sind geschlossen; neue Arbeit nur mit konkretem Branch |

## Nächster sinnvoller Schritt

Naechster sinnvoller Produktschritt: Real Assist Quick Capture Block 1 abschliessen, bevor W17 Template Library & Scheduling wieder aufgenommen wird.

## Pflege Ablauf

Vor jedem Commit oder Pull Request prüfen:

```text
1. Wurde etwas Nutzer sichtbares geändert?
2. Wurde ein technischer Meilenstein erreicht?
3. Hat sich ein offener Punkt erledigt?
4. Ist ein neues Risiko oder Todo entstanden?
5. Müssen CHANGELOG.md und PROJECT_STATUS.md angepasst werden?
```
