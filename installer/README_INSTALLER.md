# JARVIS Installer Build

## Voraussetzungen

- **Node.js 18+** — nodejs.org
- **Inno Setup 6** — jrsoftware.org/isinfo.php (nach Installation Shell neu starten)
- **Python 3.10+** — python.org (für den Ziel-PC, nicht für den Build)

## Build in einem Schritt

```bat
BUILD_INSTALLER.bat
```

Erstellt: `release\JARVIS-Setup-1.0.0.exe`

## Was der Installer tut

1. Prüft Python 3.10+ auf dem Ziel-PC (öffnet python.org wenn nicht vorhanden)
2. Installiert JARVIS nach `%LOCALAPPDATA%\JARVIS` (kein Admin nötig)
3. Erstellt Python venv + installiert alle pip-Abhängigkeiten
4. Legt Desktop-Verknüpfung + Start-Menü-Eintrag an
5. Optionaler Autostart beim Windows-Login

## Was JARVIS.exe (der Launcher) tut

1. Startet das Python-Backend (uvicorn) im Hintergrund
2. Zeigt Splash-Screen während Backend startet
3. Öffnet die JARVIS-Oberfläche im eigenen Fenster
4. Läuft im System-Tray weiter wenn das Fenster geschlossen wird
5. Beendet das Backend sauber beim Beenden

## Manuelle Build-Schritte

```bat
cd frontend
npm install
npm run build
npx electron-builder --dir --win x64
cd ..
iscc installer\JARVIS.iss
```

## Ergebnis-Struktur

```
release/
  JARVIS-Setup-1.0.0.exe   ← der fertige Installer
  electron/
    win-unpacked/
      JARVIS.exe             ← Electron-Launcher
      resources/
        backend/             ← Python-Backend
        requirements.txt
```
