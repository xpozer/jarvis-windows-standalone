<p align="center">
  <img src="docs/assets/jarvis-hero.svg" alt="JARVIS Windows Standalone — Local-First Operator Console" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/xpozer/jarvis-windows-standalone/actions/workflows/ci.yml"><img src="https://github.com/xpozer/jarvis-windows-standalone/actions/workflows/ci.yml/badge.svg" alt="Build"></a>
  <img src="https://img.shields.io/badge/version-B6.8.5-00d4ff.svg" alt="Version">
  <img src="https://img.shields.io/badge/python-3.11%20%7C%203.12-00ff88.svg" alt="Python">
  <img src="https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-e6f1ff.svg" alt="Platform">
  <img src="https://img.shields.io/badge/license-MIT-8aa1bd.svg" alt="License">
</p>

<p align="center">
  <b>Local-first Windows Operator fuer technische Elektro-Arbeitsplanung.</b><br/>
  Memory · Tools · Approval · Runbooks · Voice · DiagCenter · VDE · DGUV · Kosten · LNW
</p>

<p align="center">
  <a href="https://xpozer.github.io/jarvis-windows-standalone/"><b>Live Dashboard</b></a> ·
  <a href="#quick-install"><b>Quick Install</b></a> ·
  <a href="#demo-flow"><b>Demo Flow</b></a> ·
  <a href="#repository-navigation"><b>Repository</b></a> ·
  <a href="#sicherheit"><b>Sicherheit</b></a> ·
  <a href="docs/README.md"><b>Dokumentation</b></a>
</p>

---

## Was ist JARVIS?

JARVIS ist ein lokaler Windows Operator fuer technische Arbeitsplanung. Das Projekt verbindet Chat, Memory, Diagnose, Tool Execution, Voice, Runbooks und Approval Gates zu einem Assistenten, der Arbeitsablaeufe vorbereiten kann, ohne private Daten ungefragt in externe Dienste zu senden.

Der Fokus liegt auf Elektro Arbeitsplanung in industriellen Umgebungen: Meldungen strukturieren, Normbezug herstellen, Kostenrahmen klaeren, offene Punkte verfolgen, technische Nachweise vorbereiten und lokale Diagnosewege sichtbar machen.

JARVIS ist bewusst kein generischer Spielzeug Assistant. Das Ziel ist ein lokales Werkzeug fuer echte Arbeitsablaeufe auf Windows.

## Was JARVIS heute kann

| Bereich | Stand | Nutzen |
|---|---|---|
| Windows Standalone | vorhanden | Start, Installation, Diagnose und Wartung ueber klare Batch Einstiege |
| Operator UI | vorhanden | Iron Man HUD, Dashboard, Pages, Telemetrie und Audit Ansichten |
| Memory | vorhanden | lokale Sessions, Suche, Editor und workspacebezogener Kontext |
| Tool Engine | vorhanden | Read Tools, Write Tools mit Approval und sichtbare RiskLevel |
| Runbooks | vorhanden | mehrstufige Ablaeufe speichern, ausfuehren, abbrechen und berichten |
| Open Loop Radar | vorhanden | offene Punkte, Aufgaben, Erinnerungen und Pending Actions zusammenfuehren |
| Voice | vorhanden | Push to Talk, lokale Whisper Option, Edge TTS und Piper Fallback |
| Diagnose | vorhanden | Health Check, DiagCenter, Runtime Status, Ports, Logs und Dependencies |
| Security | vorhanden | Mic off by default, AuditLog, Approval Flow, lokale Datenkontrolle |

## Demo Flow

Der wichtigste Kernflow fuer JARVIS ist technische Arbeitsplanung aus einer realen Anfrage.

```text
Eingabe:
Kunde meldet Steckdosenpruefung nach Umbau im Labor. Bitte Arbeitsplan, Normbezug, Aufwand, offene Fragen und LNW Hinweis vorbereiten.
```

JARVIS soll daraus einen strukturierten Operator Output erzeugen:

```text
1. Arbeitsplan
2. VDE und DGUV Bezug
3. grober Aufwand und Kostenrahmen
4. offene Rueckfragen an Kunde oder Betrieb
5. Risiko Einschaetzung
6. Hinweis fuer Leistungsnachweis
7. optionales Runbook oder Markdown Protokoll
```

Dieser Flow ist der wichtigste Produktanker. Neue Features sollen diesen Ablauf stabiler, sicherer oder verstaendlicher machen.

## Quick Install

```bat
INSTALL_JARVIS.bat
```

Fuer Endnutzer bleiben nur sechs Batch Einstiegspunkte sichtbar im Root:

```text
INSTALL_JARVIS.bat
START_JARVIS.bat
UPDATE_JARVIS.bat
UNINSTALL_JARVIS.bat
DIAGNOSE.bat
REPAIR.bat
```

Falls Windows Skripte blockiert, starte die Batch Datei aus einem Terminal mit normalen Benutzerrechten. Der Installer startet PowerShell intern mit passender Execution Policy.

## Schnellstart fuer Entwicklung

Repository klonen:

```powershell
git clone https://github.com/xpozer/jarvis-windows-standalone.git
cd jarvis-windows-standalone
```

Python Umgebung vorbereiten:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -e .[dev]
```

Backend pruefen:

```powershell
jarvis version
jarvis status
jarvis-api
```

Health Check:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Frontend starten:

```powershell
cd frontend
npm install
npm run dev
```

Frontend Build pruefen:

```powershell
npm run typecheck
npm run build
```

## Repository Navigation

| Bereich | Zweck |
|---|---|
| [`backend/`](backend/) | FastAPI Backend, Routes, Services und Runtime Adapter |
| [`frontend/`](frontend/) | React Frontend, HUD UI, Hooks und Styles |
| [`jarvis/`](jarvis/) | Python Package und CLI Kern |
| [`scripts/`](scripts/) | Installer, Start, Update, Repair und Maintenance Skripte |
| [`docs/`](docs/) | Dokumentation, Roadmaps, Architektur und GitHub Pages Dashboard |
| [`tests/`](tests/) | automatisierte Tests |
| [`config/`](config/) | Beispielkonfigurationen und sichere Defaults |
| [`.github/`](.github/) | GitHub Workflows, Issue Templates und PR Templates |

Mehr Details stehen in [`docs/PROJECT_STRUCTURE.md`](docs/PROJECT_STRUCTURE.md), [`docs/ROOT_HYGIENE.md`](docs/ROOT_HYGIENE.md) und [`docs/REPO_CLEANUP_PLAN.md`](docs/REPO_CLEANUP_PLAN.md).

## Dashboard

Das HUD Dashboard liegt unter [`docs/index.html`](docs/index.html) und ist live erreichbar:

```text
https://xpozer.github.io/jarvis-windows-standalone/
```

![JARVIS Dashboard](docs/assets/jarvis-hero.svg)

## Sicherheit

JARVIS folgt einem lokalen Sicherheitsmodell.

| Prinzip | Umsetzung |
|---|---|
| Local first | keine externe Telemetrie, lokale Runtime Daten bleiben auf dem Arbeitsgeraet |
| Mic off by default | Voice startet nicht dauerhaft im Hintergrund |
| Push to Talk | Sprache wird bewusst aktiviert |
| Approval Gates | Write Tools und riskante Aktionen werden vorbereitet, nicht blind ausgefuehrt |
| RiskLevel | Tools werden nach Risiko sichtbar eingeordnet |
| AuditLog | relevante Aktionen werden lokal protokolliert |
| Private Config | lokale Runtime Daten, Tokens und private Einstellungen gehoeren nicht ins Repo |

Sicherheitsluecken bitte nicht oeffentlich als Issue melden. Details stehen in [`SECURITY.md`](SECURITY.md).

## Architektur

```mermaid
---
config:
  theme: dark
  themeVariables:
    primaryColor: "#0a0e14"
    primaryTextColor: "#e6f1ff"
    primaryBorderColor: "#00d4ff"
    lineColor: "#5b6b82"
    secondaryColor: "#0f141c"
    tertiaryColor: "#161c27"
---
flowchart TB
    User((Operator))

    subgraph Presentation["Presentation Layer"]
        Dashboard[GitHub Pages HUD]
        UI[Frontend React TypeScript]
        CLI[CLI und Diagnose]
    end

    subgraph Core["Core Runtime FastAPI"]
        API[REST API :8000]
        Audit[(AuditLog)]
        Memory[(SQLite Memory)]
    end

    subgraph Operator["Operator System"]
        Tools[Tool Engine RiskLevel]
        Plans[Multi Step Plans]
        Runbooks[Runbook Runner]
        Loops[Open Loop Radar]
    end

    subgraph Work["Work Modules"]
        SAP[SAP]
        FSM[FSM]
        Mail[Mail]
        LNW[LNW]
        VDE[VDE]
        DGUV[DGUV]
        Kosten[Kosten]
    end

    subgraph Platform["Local Platform"]
        Diag[DiagCenter]
        Sec[Security Center]
        Voice[Voice Push to Talk]
        Know[(Knowledge Index)]
    end

    Installer[/PowerShell und Batch Installer/]

    User --> Dashboard & UI & CLI
    Dashboard & UI & CLI --> API
    API --> Tools & Plans & Runbooks & Loops & Memory
    Tools -.audit.-> Audit
    Plans -.audit.-> Audit
    Runbooks -.audit.-> Audit
    Loops -.context.-> Memory
    Tools --> Work
    Work -.lookup.-> Know
    API --> Diag & Sec & Voice
    Installer ==> API & UI
```

## Skriptstruktur

Der Root bleibt bewusst schlank. Operative PowerShell Logik liegt unter `scripts/`.

```text
scripts/install/
  INSTALL_JARVIS.ps1
  FIRST_SETUP.ps1
  PRODUCT_INSTALLER.ps1
  REPAIR.ps1
  JARVIS_INSTALL_CONFIG.json

scripts/maintenance/
  CHECK_GITHUB_UPDATE.ps1
  SELF_CHECK.ps1
  check-installer-readiness.ps1
  setup-lifeos-config.ps1

scripts/dev/
  START_JARVIS.ps1
  START_DEV_FRONTEND.bat
  START_FRONTEND_CMD.bat

scripts/lib/
  Invoke-JarVISCore.ps1
```

Die Root Batch Dateien uebergeben den Projekt Root explizit an die PowerShell Wrapper. Dadurch funktionieren die verschobenen Skripte weiterhin aus einem Windows Checkout und aus einer installierten Kopie.

## Systemanforderungen

| Komponente | Empfehlung |
|---|---|
| Betriebssystem | Windows 10 oder Windows 11 |
| Python | 3.11 oder 3.12 |
| Node.js | aktuelle LTS Version |
| PowerShell | Windows PowerShell 5.1 oder PowerShell 7 |
| Speicher | mindestens 4 GB RAM, empfohlen 8 GB |
| Netzwerk | fuer Installation und Updates erforderlich, Betrieb lokal moeglich |
| Audio | optional fuer Voice Modul und Piper TTS |

## Tests

Backend:

```powershell
ruff check .
black --check .
pytest
```

Frontend:

```powershell
cd frontend
npm install
npm run typecheck
npm run build
```

## Roadmap und Status

Die detaillierte Roadmap steht nicht mehr im README Einstieg, damit der erste Eindruck klar bleibt.

| Datei | Zweck |
|---|---|
| [`PROJECT_STATUS.md`](PROJECT_STATUS.md) | aktueller Projektstand, offene Punkte, Risiken und naechster Schritt |
| [`CHANGELOG.md`](CHANGELOG.md) | versionierte Aenderungen |
| [`docs/README.md`](docs/README.md) | Dokumentationsindex |
| [`docs/OPERATOR_ROADMAP.md`](docs/OPERATOR_ROADMAP.md) | Operator Roadmap und Upgrade Linie |
| [`docs/AI_OPERATOR_BRIEFING.md`](docs/AI_OPERATOR_BRIEFING.md) | Pflicht Briefing fuer Coding KIs |
| [`docs/AI_IMPROVEMENT_PROMPT.md`](docs/AI_IMPROVEMENT_PROMPT.md) | verbindlicher Verbesserungs Prompt fuer KI gestuetzte Arbeit |
| [`docs/REPO_POLISH_REVIEW.md`](docs/REPO_POLISH_REVIEW.md) | Review der Repo Aussenwirkung und naechste PR Empfehlungen |

## Mitwirken

Bitte lies zuerst [`CONTRIBUTING.md`](CONTRIBUTING.md). Dort stehen Branch Strategie, Commit Konventionen, lokales Testen und Pull Request Hinweise.

Empfohlener Ablauf:

```powershell
git checkout main
git pull
git checkout -b feature/mein-thema
```

## Lizenz

Dieses Projekt steht unter der MIT License. Details stehen in [`LICENSE`](LICENSE).

Copyright Julien Negro.
