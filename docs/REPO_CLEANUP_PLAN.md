# Repository Cleanup Plan

Dieser Plan beschreibt, wie JARVIS Schritt fuer Schritt aufgeraeumter wirken soll, ohne Installer, CI oder laufende Arbeit zu gefaehrden.

## Ziel

Das Repository soll von der ersten GitHub Ansicht bis zur Ordnerstruktur wie ein gepflegtes Produkt wirken:

- klare README
- ruhiger Root
- logisch sortierte Dokumentation
- keine doppelten Einstiegspunkte
- keine losen Roadmap Fragmente
- klare Trennung zwischen Code, Doku, Skripten und Runtime Daten

## Phase 1: Erste Ansicht verbessern

Status: gestartet

Massnahmen:

- README als kurze Product Front Door halten
- `docs/README.md` als Dokumentationsindex einfuehren
- `docs/PROJECT_STRUCTURE.md` als Struktur Referenz einfuehren
- `docs/ROOT_HYGIENE.md` als Root Regel einfuehren
- GitHub Beschreibung und Topics setzen

Empfohlene GitHub Beschreibung:

```text
Local-first Windows operator for electrical work planning, diagnostics, memory, voice and approval-gated automation.
```

Empfohlene Topics:

```text
windows
local-first
ai-assistant
operator
fastapi
react
typescript
powershell
voice-assistant
workflow-automation
diagnostics
privacy
```

## Phase 2: Dokumentation sortieren

Ziel: `docs/` soll nicht wie ein Ablageordner wirken.

Vorgeschlagene spaetere Struktur:

```text
docs/
├─ README.md
├─ assets/
├─ architecture/
├─ operations/
├─ roadmap/
├─ security/
├─ frontend/
└─ archive/
```

Moegliche Verschiebungen:

| Von | Nach |
|---|---|
| `docs/FRONTEND_F_ROADMAP.md` | `docs/frontend/FRONTEND_F_ROADMAP.md` |
| `docs/FRONTEND_LIVING_UI_VISION.md` | `docs/frontend/FRONTEND_LIVING_UI_VISION.md` |
| `docs/lifeos-roadmap.md` | `docs/roadmap/lifeos-roadmap.md` |
| `docs/OPERATOR_ROADMAP.md` | `docs/roadmap/OPERATOR_ROADMAP.md` |
| `docs/installer-readiness.md` | `docs/operations/installer-readiness.md` |
| `docs/backend-health-check.md` | `docs/operations/backend-health-check.md` |
| `docs/diagcenter.md` | `docs/operations/diagcenter.md` |

Wichtig: Diese Verschiebung erst machen, wenn alle README Links und internen Referenzen angepasst werden.

## Phase 3: Root pruefen

Ziel: Der Root soll nur enthalten, was wirklich dort sein muss.

Pruefung:

- Gibt es doppelte Startdateien?
- Gibt es alte Roadmap oder Todo Dateien im Root?
- Gibt es generierte Dateien oder Artefakte?
- Gibt es lokale Daten, Logs oder Backups?
- Gibt es Config Dateien mit privaten Daten?

Nichts loeschen ohne Pruefung. Besser zuerst in einen eigenen PR auslagern oder archivieren.

## Phase 4: Frontend und Backend klarer abgrenzen

Ziel: Neue Entwickler finden schneller den Einstieg.

Massnahmen:

- kurze `backend/README.md` ergaenzen
- kurze `frontend/README.md` ergaenzen
- kurze `scripts/README.md` ergaenzen
- wichtigste Start und Testbefehle pro Bereich dokumentieren

## Phase 5: GitHub Templates

Ziel: Issues und PRs wirken einheitlicher.

Massnahmen:

- Pull Request Template
- Bug Report Template
- Feature Request Template
- klare Checkliste fuer Sicherheit, Tests und Doku

## Phase 6: Runtime Daten schuetzen

Ziel: Private und generierte Dateien bleiben aus Git raus.

Pruefung:

- `.gitignore` gegen Runtime Ordner pruefen
- `config/*.example.json` erlauben
- echte `config/*.json` blockieren, soweit sie privat sind
- Logs, Backups, Exports und Updates blockieren

## Nicht sofort machen

Diese Dinge wirken zwar attraktiv, sind aber riskanter und gehoeren in spaetere PRs:

- grosse Datei Umzuege quer durch `docs/`
- Umbau von `backend/` oder `frontend/` Struktur
- Loeschen alter Dateien ohne Referenzsuche
- Umbenennen von Batch Dateien
- Verschieben von Installer Dateien ohne Windows Smoke Test

## Definition von fertig

Der Cleanup ist nicht mit einem PR erledigt. Fertig ist er, wenn:

- Root ruhig wirkt
- README kurz und aktuell bleibt
- Dokumente ueber `docs/README.md` auffindbar sind
- neue Dateien nach klaren Regeln einsortiert werden
- GitHub Issues und PRs einheitliche Templates nutzen
- keine privaten oder generierten Daten auftauchen

## Naechster sinnvoller PR

Nach diesem Plan ist der naechste praktische PR:

```text
chore: add github issue and pull request templates
```

Danach:

```text
docs: add backend frontend and scripts entrypoint readmes
```

Erst danach sollten echte Datei Verschiebungen folgen.