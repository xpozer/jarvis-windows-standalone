# Projektstruktur

Diese Datei erklaert die gewuenschte Struktur des Repositorys. Sie ist der Bezugspunkt, wenn neue Dateien angelegt oder alte Dateien verschoben werden.

## Zielbild

Der erste Blick ins Repository soll ruhig und nachvollziehbar wirken:

```text
.
├─ README.md                 Einstieg fuer Nutzer und Besucher
├─ CHANGELOG.md              versionierte Aenderungen
├─ PROJECT_STATUS.md         aktueller Projektstand
├─ CONTRIBUTING.md           Mitarbeit, Branches, Tests
├─ SECURITY.md               Security Hinweise
├─ LICENSE                   Lizenz
├─ INSTALL_JARVIS.bat        Endnutzer Einstieg Installation
├─ START_JARVIS.bat          Endnutzer Einstieg Start
├─ UPDATE_JARVIS.bat         Endnutzer Einstieg Update
├─ UNINSTALL_JARVIS.bat      Endnutzer Einstieg Deinstallation
├─ DIAGNOSE.bat              Endnutzer Einstieg Diagnose
├─ REPAIR.bat                Endnutzer Einstieg Reparatur
├─ backend/                  FastAPI Backend und Services
├─ frontend/                 React Frontend und UI
├─ jarvis/                   Python Package / CLI Kern
├─ scripts/                  PowerShell, Installer und Maintenance Logik
├─ docs/                     Dokumentation und GitHub Pages Dashboard
├─ tests/                    automatisierte Tests
├─ config/                   Beispielkonfigurationen, keine privaten Secrets
└─ .github/                  Workflows, Issue und PR Templates
```

## Root Regel

Der Root ist fuer Dinge reserviert, die man sofort sehen oder starten muss.

Erlaubt im Root:

- README, Changelog, Lizenz, Security und Contribution Dateien
- sechs Batch Einstiegspunkte fuer Endnutzer
- technische Projektdateien, die Tools im Root erwarten
- zentrale Paket und Build Konfigurationen

Nicht in den Root:

- interne PowerShell Logik
- lokale Runtime Daten
- persoenliche Konfigurationen
- Screenshots ohne Bezug zur README
- lose Notizen
- alte Roadmap Fragmente
- Testausgaben, Logs, Backups oder ZIP Artefakte

## Ordner Verantwortlichkeiten

| Ordner | Zweck | Darf enthalten | Darf nicht enthalten |
|---|---|---|---|
| `backend/` | FastAPI Backend | Routes, Services, Runtime Adapter | Frontend Code, lokale Secrets |
| `frontend/` | React UI | Komponenten, Hooks, Styles, public Assets | Backend Services, Python Runtime Daten |
| `jarvis/` | Python Package | CLI und paketierter Kern | experimentelle Skripte ohne Tests |
| `scripts/` | Windows Betrieb | Installer, Start, Update, Repair, Dev Skripte | Dokumentationsentwuerfe, Runtime Logs |
| `docs/` | Dokumentation | Architektur, Roadmap, Betriebsdoku, GitHub Pages | private Daten, unfertige Scratch Dateien |
| `tests/` | Tests | Backend und Frontend Tests | manuelle Einmal Skripte |
| `config/` | Beispielkonfiguration | `.example` Dateien und sichere Defaults | echte Tokens, private LifeOS Daten |
| `.github/` | GitHub Betrieb | Workflows, Templates, Dependabot | Projektcode |

## Namensregeln

- Dokumente in `docs/` nutzen klare englische oder deutsche Namen, aber nicht beides im selben Dateinamen.
- Roadmap Dateien enden auf `roadmap.md`.
- Betriebsdokumente beschreiben den Zweck im Namen, zum Beispiel `release-zip-workflow.md`.
- Temporäre Dateien gehoeren nicht ins Repository.
- Neue UI Assets gehoeren unter `docs/assets/` oder `frontend/public/`, je nachdem wo sie genutzt werden.

## Verschieben nur in kleinen PRs

Dateien sollen nicht in grossen Sammelaktionen verschoben werden. Jeder Struktur PR soll klar sagen:

1. Was wurde verschoben?
2. Welche Links wurden angepasst?
3. Welche Skripte oder Imports koennten betroffen sein?
4. Wie wurde getestet?

## Aktuelle Prioritaet

Die ersten sichtbaren Aufraeum Schritte sind:

1. README kurz und klar halten.
2. `docs/README.md` als Dokumentationsindex pflegen.
3. Root nur mit notwendigen Dateien belassen.
4. Roadmap und Status nicht in die README zurueckwandern lassen.
5. Strukturveraenderungen erst nach Pruefung von Installer und CI machen.