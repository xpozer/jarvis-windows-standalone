# JARVIS AI Operator Briefing

Dieses Briefing ist fuer Coding-KIs, die an `docs/OPERATOR_ROADMAP.md` weiterarbeiten.

Wenn du die Operator Roadmap liest, lies diese Datei zuerst. Sie erklaert, was JARVIS werden soll, welche Ideen aus anderen Projekten uebernommen werden sollen und wo die harten Grenzen liegen.

## Zielbild

JARVIS Windows Standalone soll ein local-first Windows Operator werden:

1. Er erinnert sich an relevante Arbeit.
2. Er kann sichere Tools ausfuehren.
3. Er zeigt seine Schritte sichtbar im HUD.
4. Er bleibt kontrollierbar und auditierbar.
5. Er wirkt wie ein Assistent, nicht wie ein ueberladenes Admin-Dashboard.

JARVIS ist kein generischer Chatbot, kein Plugin-Spielplatz und kein unsichtbarer Autopilot. Die UI soll wie eine ruhige Operator-Konsole wirken: Chat, Orb, Status, Quick Actions und gezielte Module.

## Aktueller Stand

O1-O9 sind abgeschlossen und in `main` integriert:

- O1 Session Memory
- O2 Read-only Tool Engine
- O3 Ambient Frontend
- O4 Memory Search
- O5 Approval Write Tools
- O6 Tray Daemon
- O7 Memory Editor
- O8 Multi-Step Plans
- O9 Proactive Trigger Engine

Der naechste strategische Block ist die Benchmark-Upgrade-Linie:

```text
W1 Workspace Layer -> W2 Runbook Runner -> W3 Desktop Observe
W4 Skill Manager -> W5 Memory Explainability
W6 Voice Plan Control -> W7 Remote/LAN Control -> W8 Desktop Control
```

## Was aus anderen Projekten uebernommen werden soll

### AnythingLLM

Uebernehmen:

- Workspaces
- RAG-/Memory-Struktur pro Arbeitsbereich
- Agent Skills als erweiterbare Faehigkeiten

Nicht uebernehmen:

- eine ueberladene All-in-one-Workspace-UI als Startseite
- unklare Vermischung von normalem Chat und Agent-Modus

### DecisionsAI

Uebernehmen:

- Step Runner / Runbooks
- wiederholbare Arbeitsablaeufe
- Snippets und kleine sichere Automationen
- Voice als Bedienungsschicht fuer Plaene

Nicht uebernehmen:

- Remote Control ohne klares Auth-Konzept
- Desktop-Aktionen ohne sichtbare Freigabe

### DesktopCtl / WindOp-artige Windows Operatoren

Uebernehmen:

- Desktop Observe als eigene Schicht
- Fensterliste, aktives Fenster, Screenshot-Metadaten
- spaeter kontrolliertes Click/Type/App-Control

Nicht uebernehmen:

- Maus/Tastatur-Steuerung im ersten Schritt
- Shell/Delete/File-Write ohne Approval-Gate

### OpenOcto

Uebernehmen:

- Profile/Personas pro Workspace
- Voice-Kalibrierung pro Modus
- Backend-/Provider-Auswahl als kontrollierte Einstellung

Nicht uebernehmen:

- Persona-Spielerei, die die Startseite ueberfrachtet

### Zenii / Plugin-Systeme

Uebernehmen:

- lokaler API-Kern
- Skill-/Plugin-Manager
- Scheduling als spaeterer kontrollierter Layer

Nicht uebernehmen:

- Marketplace-Ausfuehrung ohne Review
- fremde Skills automatisch aktivieren

### OpenClaw-artige Agenten

Uebernehmen:

- Skills als lokale Arbeitsanweisungen
- persistente Memory
- optionale Messaging-/Remote-Kanaele spaeter

Nicht uebernehmen:

- Remote/Messaging default-on
- Skills duerfen Tools nicht am Risk-Gate vorbei ausfuehren

### MemX / lokale Memory-Forschung

Uebernehmen:

- erklaerbare Memory
- Quellen, Zeit, Workspace und Confidence
- "Warum weisst du das?"
- "Vergiss alles zu X" mit Vorschau und Bestaetigung

Nicht uebernehmen:

- automatische Fakten ohne Quelle
- Memory-Injektion ohne Nutzerkontrolle

### AURA / Voice-Agent-Pipelines

Uebernehmen:

- Voice -> Tool Use -> TTS als echter Loop
- Sprachbefehle koennen Runbooks starten, pausieren und Status vorlesen

Nicht uebernehmen:

- Always-on-Mikrofon als Default
- Audio-Aufzeichnung ohne sichtbaren Zustand

## Harte Produktregeln

- Local-first ist Standard.
- Keine Cloud-Pflicht fuer Kernfunktionen.
- Startseite bleibt clean.
- Neue Funktionen kommen als Module, Panels oder klar abgegrenzte Bereiche.
- Normale Chats und Operator-Aktionen muessen sichtbar getrennt bleiben.
- Riskante Tools brauchen explizite Freigabe.
- Jede HIGH-Risk-Aktion schreibt Audit.
- Keine Delete-/Shell-/Desktop-Control-Aktion ohne Approval.
- Kein Always-on-Mikrofon als Default.
- Keine Remote-Control ohne Auth, Audit und Opt-in.
- Memory muss sichtbar, editierbar und loeschbar sein.

## Gute Implementierungsreihenfolge

### W1 Workspace Layer

Ziel: Ordnung fuer Memory, Sessions, Tools und Proaktivitaet.

Bauen:

- `GET /workspaces`
- `POST /workspaces`
- `PATCH /workspaces/{id}`
- `DELETE /workspaces/{id}`
- `workspace_id` in Conversations
- `workspace_id` optional in `/api/chat` und `/api/chat/stream`
- Workspace-Filter fuer `/memory/sessions`, `/memory/search`, `/memory/editor`
- kompakter Workspace Switcher im Frontend

Nicht bauen:

- keine neue riesige Workspace-Startseite
- keine Desktop-Control
- keine Remote-Control

### W2 Runbook Runner

Ziel: Plaene aus O8 speichern, wiederholen und kontrolliert ausfuehren.

Bauen:

- Runbook speichern/laden
- Step wiederholen
- Step ueberspringen
- Plan abbrechen
- Ergebnisbericht
- Audit pro Run

### W3 Desktop Observe

Ziel: Windows Desktop lesen, nicht steuern.

Bauen:

- Fensterliste
- aktives Fenster
- Screenshot-Metadaten
- UI-Status

Nicht bauen:

- keine Klicks
- kein Tippen
- keine Shell

### W4 Skill Manager

Ziel: Skills kontrollierbar machen.

Bauen:

- Skills listen
- aktiv/deaktiv
- Trigger testen
- benoetigte Tools anzeigen
- Risk-Level anzeigen

### W5 Memory Explainability

Ziel: JARVIS kann begruenden, was er weiss.

Bauen:

- Quelle/Zeit/Workspace/Confidence fuer Memory
- "Warum weisst du das?"
- "Vergiss alles zu X" mit Vorschau
- Audit fuer Memory-Delete

## Anti-Patterns

Nicht tun:

- grosse UI-Rewrites ohne Not
- Startseite mit Panels vollstellen
- neue globale State-Monster im Frontend bauen
- Endpoints brechen oder Response-Formate aendern
- riskante Aktionen direkt aus Skills starten
- JSON-Waende als Hauptansicht anzeigen
- neue externe Dependencies ohne klaren Grund einfuehren
- Remote/Voice/Desktop-Control heimlich aktivieren

## Erwartete Arbeitsweise

1. Repo-Zustand pruefen.
2. Roadmap und dieses Briefing lesen.
3. Tests zuerst schreiben.
4. Minimal implementieren.
5. Bestehende UI-Sprache erhalten.
6. `CHANGELOG.md` und `PROJECT_STATUS.md` aktualisieren.
7. Verifizieren:

```powershell
python -m pytest
cd frontend
npm run typecheck
npm run build
```

8. Deutsch, kurz und konkret zusammenfassen.

## Naechster konkreter Prompt

Wenn kein anderer Auftrag vorliegt, starte mit:

```text
Baue W1 Workspace Layer gemaess docs/OPERATOR_ROADMAP.md und docs/AI_OPERATOR_BRIEFING.md.
Arbeite test-first, rueckwaertskompatibel und ohne die Startseite zu ueberladen.
```
