@echo off
setlocal
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
  set "PYTHON_EXE=.venv\Scripts\python.exe"
) else (
  set "PYTHON_EXE=py -3"
)

echo Starting JARVIS Desktop App...
%PYTHON_EXE% -m jarvis.desktop_app %*

if errorlevel 1 (
  echo.
  echo JARVIS Desktop App failed to start.
  echo Try DIAGNOSE.bat or START_JARVIS.bat for technical details.
  pause
)

endlocal
