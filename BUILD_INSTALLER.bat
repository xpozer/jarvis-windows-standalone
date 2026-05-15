@echo off
setlocal EnableExtensions EnableDelayedExpansion
cd /d "%~dp0"

echo.
echo  +======================================+
echo  ^|     JARVIS  Installer  Builder       ^|
echo  +======================================+
echo.

:: ── Selbst-Update via git ─────────────────────────────────────────────────────
where git >/dev/null 2>&1
if not errorlevel 1 (
  echo  [AUTO] Hole aktuellsten Stand von GitHub...
  git pull --quiet
  if errorlevel 1 ( echo  [WARN] git pull fehlgeschlagen - fahre mit lokalem Stand fort. )
)

:: ── Node.js pruefen / installieren ───────────────────────────────────────────
where npm >/dev/null 2>&1
if errorlevel 1 (
  echo  [AUTO] Node.js nicht gefunden. Installiere via winget...
  winget install OpenJS.NodeJS.LTS --silent --accept-package-agreements --accept-source-agreements
  if errorlevel 1 (
    echo  FEHLER: Node.js Installation fehlgeschlagen. Bitte manuell: https://nodejs.org/
    pause & exit /b 1
  )
  set "PATH=%PATH%;%ProgramFiles%\nodejs;%APPDATA%\npm"
  where npm >/dev/null 2>&1
  if errorlevel 1 (
    echo  Bitte CMD neu starten und BUILD_INSTALLER.bat erneut ausfuehren.
    pause & exit /b 1
  )
  echo  OK: Node.js installiert
)

:: ── Inno Setup pruefen / installieren ────────────────────────────────────────
set "PATH=%PATH%;%ProgramFiles(x86)%\Inno Setup 6;%ProgramFiles%\Inno Setup 6;%LocalAppData%\Programs\Inno Setup 6"
where iscc >/dev/null 2>&1
if errorlevel 1 (
  echo  [AUTO] Inno Setup nicht gefunden. Installiere via winget...
  winget install JRSoftware.InnoSetup --silent --accept-package-agreements --accept-source-agreements
  if errorlevel 1 (
    echo  FEHLER: Inno Setup Installation fehlgeschlagen. Bitte manuell: https://jrsoftware.org/isinfo.php
    pause & exit /b 1
  )
  set "PATH=%PATH%;%ProgramFiles(x86)%\Inno Setup 6;%ProgramFiles%\Inno Setup 6"
  where iscc >/dev/null 2>&1
  if errorlevel 1 (
    echo  Bitte CMD neu starten und BUILD_INSTALLER.bat erneut ausfuehren.
    pause & exit /b 1
  )
  echo  OK: Inno Setup installiert
)

:: ── Step 1: Frontend Build ────────────────────────────────────────────────────
echo.
echo [1/4] Frontend bauen...
cd frontend
call npm install --silent 2>/dev/null
if errorlevel 1 ( call npm install )
call npm run build
if errorlevel 1 (
  echo  FEHLER: Frontend-Build fehlgeschlagen.
  cd ..
  pause & exit /b 1
)
cd ..
echo  OK: Frontend gebaut

:: ── Step 2: Electron Build ────────────────────────────────────────────────────
echo.
echo [2/4] Electron-App bauen...
set CSC_IDENTITY_AUTO_DISCOVERY=false
cd frontend
call npx --yes electron-builder --dir --win --x64
if errorlevel 1 (
  echo  FEHLER: Electron-Build fehlgeschlagen.
  cd ..
  pause & exit /b 1
)
cd ..
if not exist "release\electron\win-unpacked\JARVIS.exe" (
  echo  FEHLER: JARVIS.exe wurde nicht erstellt.
  pause & exit /b 1
)
echo  OK: Electron-App erstellt

:: ── Step 3: Inno Setup ────────────────────────────────────────────────────────
echo.
echo [3/4] Installer bauen...
iscc "installer\JARVIS.iss"
if errorlevel 1 (
  echo  FEHLER: Inno Setup fehlgeschlagen.
  pause & exit /b 1
)

:: ── Done ──────────────────────────────────────────────────────────────────────
echo.
echo [4/4] Fertig!
echo.
if exist "release\JARVIS-Setup-1.0.0.exe" (
  echo  +======================================================+
  echo  ^|  Installer: release\JARVIS-Setup-1.0.0.exe          ^|
  echo  +======================================================+
) else (
  for %%f in (release\JARVIS-Setup-*.exe) do echo  Installer: %%f
)
echo.
pause
exit /b 0
