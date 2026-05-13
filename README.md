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
  <a href="#roadmap-extension"><b>Roadmap</b></a> ·
  <a href="#sicherheit"><b>Sicherheit</b></a> ·
  <a href="ROADMAP.md"><b>Full Roadmap</b></a>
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

## Roadmap Extension

JARVIS is built on six completed core blocks and now expands into ecosystem compatibility and industrial plugin distribution.

| Block | Status | Capability |
|---|---:|---|
| B1 Foundation | Complete | Data model, 14 JSON stores, AuditLog, AgentRegistry |
| B2 Agent System | Complete | ToolRegistry, RiskLevels, ConfirmationFlow, schema validation, DiagAgent |
| B3 WorkAgent + Knowledge | Complete | SAP, Mail, LNW, FSM, VDE, DGUV, cost logic, source-based knowledge chunks |
| B4 DiagCenter 2.0 + Security | Complete | Log analysis, error-to-fix mapping, WindowsAllowlist |
| B5 Dashboard + UI | Complete | 13 UI pages, GitHub Pages dashboard, voice with mic default off |
| B6 Installer + QA | Complete | Windows installer, repair flow, QA suite, code-signing-ready release path |
| B7 SkillCompat | Planned | agentskills.io-compatible skill installation, sandboxing, RiskLevel mapping and AuditLog integration |
| B8 IndustrialPlugin | Planned | `jarvis-industrial-de` as OpenJarvis-compatible skill pack and JARVIS-native industrial plugin |

### B7 SkillCompat

B7 makes JARVIS compatible with agentskills.io-style skill manifests without copying external code. JARVIS will discover, validate, install, sandbox, execute, audit and revoke compatible skills while preserving AgentRegistry, ToolRegistry, RiskLevels, ConfirmationFlow, AuditLog, DiagCenter 2.0 and WindowsAllowlist.

Target users:

- local-first AI users who want community skills without giving up auditability
- skill authors who want a Windows-native runtime with safety boundaries
- Hermes Agent and OpenClaw-compatible skill catalog users
- OpenJarvis ecosystem users who need an industrial Windows operator

### B8 IndustrialPlugin

B8 creates `jarvis-industrial-de`, a separate industrial skill repository distributed as both an OpenJarvis-compatible skill pack and a JARVIS-native plugin. Initial modules: VDE Lookup, SAP Offer Builder, Leistungsnachweis Generator, Cable Calc and IM Quizmaster.

Target users:

- German-speaking electrical planners and maintenance teams
- industrial service providers
- OpenJarvis users looking for domain-specific skills
- Industriemeister learners preparing BwHa, MIKP, ZIB and NTG

### Why JARVIS over alternatives

| Capability | JARVIS | OpenJarvis | isair/jarvis | Microsoft JARVIS |
|---|---|---|---|---|
| Primary focus | Windows-native industrial operator | Local-first personal AI framework | Private local voice assistant | Research system connecting LLMs with ML models |
| Windows standalone | Yes | Partial via WSL2 | Limited / project-dependent | Not Windows-operator focused |
| Industrial workflows | First-class | Not core focus | Not core focus | Not core focus |
| German electrical planning focus | First-class | No | No | No |
| AgentRegistry | Yes | Agent framework primitives | Agent-like assistant | Research orchestration |
| Tool RiskLevels | Yes | Different model | MCP/tool control, different model | Research tool orchestration |
| ConfirmationFlow | Yes | Varies by agent | Different UX | Research oriented |
| AuditLog | First-class | Traces/eval focus | Privacy/redaction focus | Research logs |
| Self-healing diagnostics | DiagCenter 2.0 | Doctor-style diagnostics | Local assistant diagnostics vary | Not productized for Windows operations |
| WindowsAllowlist boundary | Yes | No dedicated Windows allowlist model | Not the same model | No |
| Skill ecosystem bridge | B7 planned | Native skill ecosystem | MCP/tool ecosystem | Not agentskills.io focused |
| Industrial plugin strategy | B8 planned | Can host compatible skill pack | No industrial distribution focus | No |
| License | MIT | Apache 2.0 | Project license applies | MIT |

Full roadmap: [`ROADMAP.md`](ROADMAP.md). Architecture docs: [`docs/architecture/B7_SKILLCOMPAT.md`](docs/architecture/B7_SKILLCOMPAT.md) and [`docs/architecture/B8_INDUSTRIAL_PLUGIN.md`](docs/architecture/B8_INDUSTRIAL_PLUGIN.md).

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

See [`docs/architecture/B7_SKILLCOMPAT.md`](docs/architecture/B7_SKILLCOMPAT.md), [`docs/architecture/B8_INDUSTRIAL_PLUGIN.md`](docs/architecture/B8_INDUSTRIAL_PLUGIN.md) and [`COMPARISON.md`](COMPARISON.md).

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

| Datei | Zweck |
|---|---|
| [`ROADMAP.md`](ROADMAP.md) | B1 to B8 roadmap |
| [`PROJECT_STATUS.md`](PROJECT_STATUS.md) | aktueller Projektstand, offene Punkte, Risiken und naechster Schritt |
| [`CHANGELOG.md`](CHANGELOG.md) | versionierte Aenderungen |
| [`LAUNCH.md`](LAUNCH.md) | 90-day launch plan for B7 and B8 |
| [`COMPARISON.md`](COMPARISON.md) | comparison against OpenJarvis, isair/jarvis and Microsoft JARVIS |
| [`docs/AI_IMPROVEMENT_PROMPT.md`](docs/AI_IMPROVEMENT_PROMPT.md) | verbindlicher Verbesserungs Prompt fuer KI gestuetzte Arbeit |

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
