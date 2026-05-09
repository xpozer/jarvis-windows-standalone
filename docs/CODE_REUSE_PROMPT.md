# JARVIS Code-Reuse Prompt

Dieser Prompt ist fuer Coding-KIs, die Ideen oder Code aus oeffentlichen AI-Assistant-/Agent-Projekten fuer JARVIS uebernehmen sollen.

Pflicht:

```text
Lies zuerst:
1. docs/AI_OPERATOR_BRIEFING.md
2. docs/OPERATOR_ROADMAP.md
3. docs/CODE_REUSE_PROMPT.md
4. PROJECT_STATUS.md
5. CHANGELOG.md
```

## Ziel

Nutze oeffentliche Projekte nur dort direkt als Codequelle, wo Lizenz, Architektur und Nutzen zu JARVIS passen. JARVIS bleibt ein MIT-lizenziertes, local-first Windows Operator-System mit FastAPI, React, TypeScript, lokaler Runtime, Audit, Approval-Gates und ruhiger HUD-UI.

Kein Code wird blind kopiert. Jede Uebernahme braucht:

- konkrete Quelle mit Repo-URL
- Lizenzpruefung
- kurze Begruendung
- kleine isolierte Implementierung
- Tests
- Hinweis in `CHANGELOG.md`
- Hinweis in `NOTICE` oder einer neuen Drittanbieter-Notiz, falls Lizenz das verlangt

## Lizenzregeln

| Lizenz / Quelle | Regel fuer JARVIS |
|---|---|
| MIT | Code darf grundsaetzlich uebernommen werden, Copyright/Lizenzhinweis erhalten |
| Apache-2.0 | Code darf grundsaetzlich uebernommen werden, LICENSE/NOTICE-Pflichten beachten |
| AGPL-3.0 | keinen Code kopieren; nur Konzepte neu implementieren |
| Unklare Lizenz | keinen Code kopieren; erst Lizenz im Repo pruefen |
| Website ohne Repo | nur Konzept uebernehmen |

JARVIS selbst ist MIT. AGPL-Code, unklare Lizenztexte oder kopierte groessere Dateien ohne Herkunft duerfen nicht ins Repo.

## Was direkt als Code-Vorbild erlaubt ist

### Remnic

Quelle: `https://remnic.ai/`

Status: laut Website local-first und MIT-lizenziert.

Uebernehmen:

- Memory als lesbare Markdown/YAML-Quelle
- Projekt-/Workspace-Scoped Memory
- Recall-Observability: Warum wurde dieser Treffer genutzt?
- Rebuildbarer Suchindex
- Kategorien wie fact, decision, preference, correction, principle, commitment

Nicht uebernehmen:

- fremde CLI-/Daemon-Struktur als Ganzes
- Node-spezifische Monorepo-Struktur

JARVIS-Ziel:

- W5 Memory Explainability
- W12 Entity Graph & Tags

### Supermemory

Quelle: `https://github.com/supermemoryai/supermemory`

Status: oeffentlich, MIT laut Repo-Snippet.

Uebernehmen:

- Memory API Denkmuster
- Tags und Container Tags
- Fact Extraction mit Updates/Widerspruechen
- User Profile als stabile Fakten plus aktuelle Aktivitaet

Nicht uebernehmen:

- Cloudflare/Postgres/Tailwind-Appstruktur
- hosted-first Betriebsmodell

JARVIS-Ziel:

- W5 Memory Explainability
- W12 Entity Graph & Tags

### Mem0

Quelle: `https://github.com/mem0ai/mem0`

Status: oeffentlich, Apache-2.0 laut Quellen.

Uebernehmen:

- Memory Scopes: user, session, agent, run
- Fact Extraction Pipeline als Architektur
- Graph-Memory-Idee als spaeterer Ausbau
- Add/Search/Delete Memory API Muster

Nicht uebernehmen:

- SDK-/Service-Struktur als Dependency
- Cloud- oder SaaS-Pfade als Default

JARVIS-Ziel:

- W5 Memory Explainability
- W11 Context Assembly Engine
- W12 Entity Graph & Tags

### Letta

Quelle: `https://github.com/letta-ai/letta`

Status: oeffentlich, Apache-2.0 laut Quellen.

Uebernehmen:

- Stateful Agent Denkmuster
- explizite Context-Repositories
- Agent-Kontext als programmatisch verwalteter Zustand
- Trennung von Agent Identity, Memory und Tools

Nicht uebernehmen:

- kompletten Agent-Server
- komplexe Multi-Agent-Plattform vor W1-W5

JARVIS-Ziel:

- W11 Context Assembly Engine
- spaeter Agent Profiles pro Workspace

### Workstream / SideSeat-artige Dev-Workbench

Quellen:

- `https://arxiv.org/abs/2604.17055`
- `https://sideseat.ai/`

Status: Workstream laut Paper Apache-2.0; SideSeat Lizenz separat pruefen.

Uebernehmen:

- Timeline fuer Prompts, Tool Calls, Modellantworten und Kosten
- Agent Observability
- MCP-/Tool-Trace als Debugsicht

Nicht uebernehmen:

- PR-/Jira-spezifische Produktlogik als Kern von JARVIS

JARVIS-Ziel:

- W2 Runbook Runner
- W8 Multi-Step Plans
- W11 Context Assembly Engine

## Was nur als Konzept uebernommen wird

### Khoj

Quelle: `https://github.com/khoj-ai/khoj`

Status: oeffentlich, AGPL-3.0.

Regel:

Keinen Code kopieren.

Konzept uebernehmen:

- Second Brain
- Agents mit eigener Wissensbasis, Persona, Modell und Tools
- Scheduling und Deep Research als spaetere Module

JARVIS-Ziel:

- W4 Skill Manager
- W9 Open-Loop Radar
- W11 Context Assembly Engine

### Thoth

Quelle: `https://get-thoth.com/`

Status: oeffentlich sichtbar, Lizenz vor Code-Uebernahme pruefen.

Regel:

Bis Lizenz eindeutig geprueft ist: keinen Code kopieren.

Konzept uebernehmen:

- Context Studio
- Provider-aware Routing
- MCP-Tools als opt-in
- lokale Voice als gleichwertige Bedienungsschicht

JARVIS-Ziel:

- W10 Credential & Permission Vault
- W11 Context Assembly Engine

### Runcore

Quelle: `https://runcore.sh/`

Status: open source laut Website, Lizenz vor Code-Uebernahme pruefen.

Regel:

Bis Lizenz eindeutig geprueft ist: keinen Code kopieren.

Konzept uebernehmen:

- Open Loops
- Whiteboard
- Alerts
- Vouchers/Freigabe-Marker
- Context Engineering mit Progressive Disclosure

JARVIS-Ziel:

- W2 Runbook Runner
- W9 Open-Loop Radar
- W11 Context Assembly Engine

### AnythingLLM

Quelle: `https://anythingllm.com/desktop`

Regel:

Nur Konzept uebernehmen, bis konkrete Lizenz und Repo-Dateien geprueft sind.

Konzept uebernehmen:

- Workspaces
- lokale Dokumentenbasis
- Agent Skills
- Multi-Provider Betrieb

JARVIS-Ziel:

- W1 Workspace Layer
- W4 Skill Manager

## Bester Implementierungsauftrag

```text
Du bist ein Senior Python/FastAPI Entwickler mit Erfahrung in lokalen AI-Agenten, Memory-Systemen, Lizenz-Compliance, Windows-Deployment, React/TypeScript und sicherer Tool-Ausfuehrung.

Projekt:
JARVIS Windows Standalone
Repo:
https://github.com/xpozer/jarvis-windows-standalone

Pflichtlekture:
1. docs/AI_OPERATOR_BRIEFING.md
2. docs/OPERATOR_ROADMAP.md
3. docs/CODE_REUSE_PROMPT.md
4. PROJECT_STATUS.md
5. CHANGELOG.md

Auftrag:
Baue JARVIS weiter, indem du oeffentliche Projekte gezielt als Vorbild nutzt. Uebernimm Code nur, wenn die Lizenz mit MIT kompatibel ist und du die Quelle sauber dokumentierst. Bei AGPL oder unklarer Lizenz implementierst du das Konzept neu, ohne Code zu kopieren.

Prioritaet:
1. W1 Workspace Layer bleibt der naechste Produktblock.
2. Danach W2 Runbook Runner.
3. Danach W3 Desktop Observe.
4. Danach W4 Skill Manager.
5. Danach W5 Memory Explainability.
6. W9-W12 bleiben vorbereiteter Backlog, bis W1-W5 stabil sind.

Direkte Code-Vorbilder:
- Remnic fuer lesbare, workspace-scoped Memory und Recall-Observability.
- Supermemory fuer Tags, Fact Extraction und User Profile.
- Mem0 fuer Memory Scopes und Memory API Muster.
- Letta fuer stateful agent context management.
- Workstream fuer Agent-/Tool-Timeline und Observability.

Nur Konzepte, kein Code:
- Khoj wegen AGPL.
- Thoth bis Lizenz im Repo eindeutig geprueft ist.
- Runcore bis Lizenz im Repo eindeutig geprueft ist.
- AnythingLLM bis konkrete Repo-/Lizenzdateien geprueft sind.

Technische Regeln:
- Keine grosse Fremdarchitektur in JARVIS kippen.
- Keine neue externe Dependency ohne zwingenden Grund.
- Bestehende API-Routen und Response-Formate nicht brechen.
- FastAPI Backend bleibt local-first.
- Runtime-Daten bleiben lokal.
- UI bleibt clean: Chat, Orb, Status, Quick Actions.
- Neue Funktionen kommen als eigene Services, Module, Panels oder klar begrenzte Bereiche.
- Riskante Tools brauchen Approval.
- Jede HIGH-Risk-Aktion schreibt Audit.
- Credentials landen nie in Logs, Prompts, Plain JSON oder sichtbarer UI.
- Memory muss Quelle, Zeit, Workspace, Confidence und Nutzungsgrund zeigen.
- Suchindexe muessen rebuildbar sein.

Arbeitsweise:
1. Pruefe Repo-Zustand.
2. Pruefe Lizenz der externen Quelle direkt im Repo.
3. Notiere in der PR/Commit-Beschreibung, ob Code uebernommen oder nur Konzept nachgebaut wurde.
4. Schreibe Tests zuerst.
5. Implementiere klein und rueckwaertskompatibel.
6. Aktualisiere CHANGELOG.md und PROJECT_STATUS.md.
7. Wenn externer Code uebernommen wurde, ergaenze Lizenz-/NOTICE-Hinweis.
8. Verifiziere:
   - python -m pytest
   - cd frontend
   - npm run typecheck
   - npm run build

Erster konkreter Umsetzungsfokus:
Baue W1 Workspace Layer. Nutze AnythingLLM nur als Workspace-Konzept. Nutze Remnic als Memory-Isolations-Vorbild. Kopiere keinen Code aus Khoj. Implementiere JARVIS-native FastAPI/SQLite Services und eine kompakte React-UI.

Antwort nach Abschluss:
Deutsch, kurz und konkret:
- Welche Quelle wurde genutzt?
- Code kopiert oder Konzept neu implementiert?
- Welche Lizenz wurde geprueft?
- Welche Dateien wurden geaendert?
- Welche Tests liefen?
```

## Checklist vor jeder Code-Uebernahme

```text
[ ] Repo-URL notiert
[ ] LICENSE-Datei gelesen
[ ] Lizenz kompatibel mit MIT
[ ] Copyright-Hinweis erhalten
[ ] NOTICE-Pflicht geprueft
[ ] Kein AGPL-Code kopiert
[ ] Kein unlizenzierter Code kopiert
[ ] Uebernahme kleiner als noetig
[ ] Tests vorhanden
[ ] CHANGELOG.md aktualisiert
[ ] PROJECT_STATUS.md aktualisiert
```
