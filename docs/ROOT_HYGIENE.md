# Root Hygiene

Der Repository Root ist die erste Ansicht auf GitHub. Er soll ruhig, professionell und eindeutig wirken.

## Grundsatz

Der Root beantwortet nur drei Fragen:

1. Was ist das Projekt?
2. Wie starte ich es?
3. Wo finde ich den Rest?

Alles andere gehoert in Unterordner.

## Erlaubte Root Dateien

| Datei | Grund |
|---|---|
| `README.md` | erster Einstieg fuer GitHub Besucher |
| `CHANGELOG.md` | versionierte Aenderungen |
| `PROJECT_STATUS.md` | aktueller Projektstand |
| `CONTRIBUTING.md` | Mitarbeit und PR Regeln |
| `SECURITY.md` | Security Kontakt und Regeln |
| `LICENSE` | Lizenz |
| `.gitignore` | Git Hygiene |
| Paket und Build Dateien | werden von Tools im Root erwartet |

## Erlaubte Root Batch Dateien

Nur diese sechs Batch Dateien bleiben fuer Endnutzer sichtbar:

```text
INSTALL_JARVIS.bat
START_JARVIS.bat
UPDATE_JARVIS.bat
UNINSTALL_JARVIS.bat
DIAGNOSE.bat
REPAIR.bat
```

Alle weiteren Batch oder PowerShell Dateien gehoeren unter `scripts/`.

## Nicht erlaubt im Root

```text
*.log
*.zip
*.tmp
*.bak
*_old.*
*_backup.*
notes*.md
scratch*.md
TODO_*.md
local_*.json
runtime Daten
private Konfigurationen
```

## Dokumentationsregel

Neue laengere Dokumente gehoeren nach `docs/` und muessen in `docs/README.md` eingetragen werden.

README bleibt kurz und produktnah. Tiefere Details wandern in eigene Dokumente.

## Script Regel

Root Batch Dateien sind nur Wrapper. Operative Logik liegt in:

```text
scripts/install/
scripts/maintenance/
scripts/dev/
scripts/lib/
```

## Runtime Regel

Lokale Daten duerfen nicht im Root landen. Dafuer gibt es je nach Zweck:

```text
data/
logs/
backups/
diagnostics/
exports/
updates/
```

Diese Ordner muessen soweit moeglich durch `.gitignore` geschuetzt bleiben.

## PR Checkliste fuer Root Aenderungen

Vor jedem PR mit Root Aenderungen pruefen:

- Ist die Datei wirklich fuer die erste Ansicht notwendig?
- Kann sie stattdessen nach `docs/`, `scripts/`, `config/` oder `tests/`?
- Brechen Installer oder Batch Einstiege durch die Aenderung?
- Sind README Links noch korrekt?
- Wurde `docs/README.md` aktualisiert?

## Ziel

Ein neuer Besucher soll beim ersten Blick nicht das Gefuehl haben, in einem Experiment Ordner zu stehen. Der Root soll wie ein Produkt wirken, nicht wie ein Schreibtisch.