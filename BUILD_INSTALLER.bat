@echo off
setlocal EnableExtensions
cd /d "%~dp0"

echo.
echo  ╔══════════════════════════════════════╗
echo  ║     JARVIS  Installer  Builder       ║
echo  ╚══════════════════════════════════════╝
echo.

:: ── Step 1: Frontend Build ────────────────────────────────────────────────────
echo [1/4] Frontend bauen (Vite)...
cd frontend
call npm install --silent 2>nul
if errorlevel 1 ( call npm install )
call npm run build
if errorlevel 1 (
  echo.
  echo  FEHLER: Frontend-Build fehlgeschlagen.
  cd ..
  pause & exit /b 1
)
cd ..
echo  OK: Frontend gebaut ^(frontend\dist\^)
echo.

:: ── Step 2: Electron Build ────────────────────────────────────────────────────
echo [2/4] Electron-App bauen (electron-builder)...
set CSC_IDENTITY_AUTO_DISCOVERY=false
cd frontend
call npx --yes electron-builder --dir --win --x64
if errorlevel 1 (
  echo.
  echo  FEHLER: Electron-Build fehlgeschlagen.
  echo  Tipp: npm install stellen sicher dass electron-builder vorhanden ist.
  cd ..
  pause & exit /b 1
)
cd ..

if not exist "release\electron\win-unpacked\JARVIS.exe" (
  echo.
  echo  FEHLER: JARVIS.exe wurde nicht erstellt.
  echo  Erwartet: release\electron\win-unpacked\JARVIS.exe
  pause & exit /b 1
)
echo  OK: Electron-App erstellt ^(release\electron\win-unpacked\^)
echo.

:: ── Step 3: Inno Setup ────────────────────────────────────────────────────────
echo [3/4] Inno Setup...
set "PATH=%PATH%;%ProgramFiles(x86)%\Inno Setup 6;%ProgramFiles%\Inno Setup 6;%LocalAppData%\Programs\Inno Setup 6"
where iscc >nul 2>&1
if errorlevel 1 (
  echo.
  echo  FEHLER: Inno Setup ^(iscc^) nicht gefunden.
  echo  Download: https://jrsoftware.org/isinfo.php
  echo  Nach der Installation Shell neu starten.
  pause & exit /b 1
)
iscc "installer\JARVIS.iss"
if errorlevel 1 (
  echo.
  echo  FEHLER: Inno Setup fehlgeschlagen.
  pause & exit /b 1
)

:: ── Done ──────────────────────────────────────────────────────────────────────
echo.
echo [4/4] Fertig!
echo.
if exist "release\JARVIS-Setup-1.0.0.exe" (
  echo  ╔══════════════════════════════════════════════════════╗
  echo  ║  Installer: release\JARVIS-Setup-1.0.0.exe          ║
  echo  ╚══════════════════════════════════════════════════════╝
) else (
  echo  Installer: release\JARVIS-Setup-*.exe
)
echo.
pause
exit /b 0
