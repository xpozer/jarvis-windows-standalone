# Quick Capture

Quick Capture ist der schnelle lokale Eingang fuer Gedanken, Reminder, Aufgaben und Arbeitsnotizen.

## Modulstruktur

```text
app.py           verbindet Popup, Klassifikation und Speicherung
hotkey.py        globaler Hotkey Listener, spaeter Strg Shift Space
popup.py         kleines Always On Top Eingabefenster
classifier.py    lokale Erstklassifikation
voice_input.py   vorbereiteter Voice Stub
persistence.py   lokale SQLite Speicherung
__main__.py      einmaliger lokaler Teststart
```

## Lokaler Teststart

Aus dem Repository Root:

```powershell
jarvis quickcapture --status
python -m backend.quickcapture
```

Optionaler Hotkey Start:

```powershell
jarvis quickcapture --hotkey
```

Der Hotkey bleibt ein bewusster Startmodus. Ohne `--hotkey` wird kein globaler Listener aktiviert.

Voice Capture ist ebenfalls opt-in. Der aktuelle Stand nimmt keine dauerhafte Mikrofonaufnahme vor, sondern stellt einen lokalen Audio-Transkriptionspfad fuer bewusst uebergebene Audio-Daten bereit. Die Transkription nutzt den bestehenden lokalen Whisper Wrapper, sofern `faster-whisper` installiert ist.

Im Popup zeigt `Strg M` zuerst den aktuellen Voice-Status sichtbar an. Dadurch startet keine Mikrofonaufnahme ohne vorheriges Feedback.

Manuelle Reklassifikation:

```powershell
jarvis quickcapture reclassify <capture-id> task
```

Die urspruengliche Kategorie bleibt erhalten; die Korrektur wird lokal als `corrected_category` gespeichert.

Status-Feedback:

```powershell
jarvis quickcapture --status
```

Der Status zeigt Speicherpfad, Capture-Anzahl, Korrektur-Anzahl, letzten Eintrag, Voice-Verfuegbarkeit und Privacy-Hinweis.

Review Queue:

```powershell
jarvis quickcapture review --limit 20
jarvis quickcapture review --done <capture-id>
```

Die Queue bleibt lokal und zeigt ungesichtete Captures in Erfassungsreihenfolge.

Smoke Check:

```powershell
jarvis quickcapture smoke
jarvis quickcapture smoke --manual
```

Der Smoke Check oeffnet kein Popup und startet keinen Listener. `--manual` zeigt die Windows-Schritte fuer den echten Hotkey-Test.

Hotkey Runtime:

```powershell
pip install -e .[quickcapture]
```

Der globale Hotkey nutzt optional `pynput`. Am 2026-05-13 wurde der Windows Hotkey Loopback Smoke lokal mit `HOTKEY_LOOPBACK_OK` ausgefuehrt.

## Bedienung

```text
Enter          speichert mit Auto Klassifikation
Strg Enter     speichert ohne Klassifikation als plain note
Esc            schliesst ohne Speicherung
Strg M         reserviert fuer Voice Capture
Strg R         reserviert fuer Reklassifikation
```

## Datenschutz

Quick Capture speichert lokal unter:

```text
local_data/quickcapture.sqlite3
```

Der Ordner `local_data/` ist in `.gitignore` ausgeschlossen.

## Aktuelle Kategorien

```text
reminder
banf-vorbereitung
learning
task
idea
note
```

## Stand

Der Quick-Capture-Block ist abgeschlossen. Naechster Roadmap-Block ist Pre Meeting Briefing und Post Meeting Capture.
