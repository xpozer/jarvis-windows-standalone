; JARVIS Windows Standalone - Inno Setup 6 Installer
; Ein Klick - alles wird automatisch eingerichtet.

#define AppName      "JARVIS"
#define AppVersion   "1.0.0"
#define AppPublisher "xpozer"
#define AppURL       "https://github.com/xpozer/jarvis-windows-standalone"
#define AppExeName   "JARVIS.exe"
#define ElectronBuild "..\release\electron\win-unpacked"

[Setup]
AppId={{B4A1C2D3-E5F6-7890-ABCD-EF1234567890}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher={#AppPublisher}
AppPublisherURL={#AppURL}
AppSupportURL={#AppURL}/issues
AppUpdatesURL={#AppURL}/releases
DefaultDirName={localappdata}\{#AppName}
DefaultGroupName={#AppName}
AllowNoIcons=yes
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=..\release
OutputBaseFilename=JARVIS-Setup-{#AppVersion}
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\{#AppExeName}
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
DisableProgramGroupPage=yes
WizardSizePercent=110

[Languages]
Name: "german";  MessagesFile: "compiler:Languages\German.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon";   Description: "Desktop-Verknuepfung erstellen";           GroupDescription: "Verknuepfungen:"
Name: "startmenuicon"; Description: "Startmenue-Eintrag erstellen";              GroupDescription: "Verknuepfungen:"
Name: "autostart";     Description: "JARVIS automatisch mit Windows starten";    GroupDescription: "Autostart:"; Flags: unchecked

[Files]
Source: "{#ElectronBuild}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#AppName}";                Filename: "{app}\{#AppExeName}"; Tasks: startmenuicon
Name: "{group}\{#AppName} Deinstallieren"; Filename: "{uninstallexe}";      Tasks: startmenuicon
Name: "{autodesktop}\{#AppName}";          Filename: "{app}\{#AppExeName}"; Tasks: desktopicon

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; \
  ValueType: string; ValueName: "{#AppName}"; \
  ValueData: """{app}\{#AppExeName}"""; \
  Flags: uninsdeletevalue; Tasks: autostart

[Run]
; 1. Python automatisch installieren falls fehlend
Filename: "{cmd}"; \
  Parameters: "/c where python >/dev/null 2>&1 || winget install Python.Python.3.11 --silent --scope user --accept-package-agreements --accept-source-agreements"; \
  StatusMsg: "Python wird geprueft / installiert..."; \
  Flags: runhidden waituntilterminated

; 2. Ollama automatisch installieren falls fehlend
Filename: "{cmd}"; \
  Parameters: "/c where ollama >/dev/null 2>&1 || winget install Ollama.Ollama --silent --accept-package-agreements --accept-source-agreements"; \
  StatusMsg: "Ollama KI-Engine wird geprueft / installiert..."; \
  Flags: runhidden waituntilterminated

; 3. Python venv + Abhaengigkeiten einrichten
Filename: "{cmd}"; \
  Parameters: "/c python -m venv ""{app}\.venv"" && ""{app}\.venv\Scripts\python.exe"" -m pip install --upgrade pip --quiet && ""{app}\.venv\Scripts\python.exe"" -m pip install -r ""{app}\resources\requirements.txt"" --quiet"; \
  WorkingDir: "{app}"; \
  StatusMsg: "Python-Abhaengigkeiten werden installiert..."; \
  Flags: runhidden waituntilterminated

; 4. KI-Modell laden (einmalig ~3.4 GB)
Filename: "{cmd}"; \
  Parameters: "/c ollama pull qwen3.5:4b"; \
  StatusMsg: "KI-Modell wird geladen (einmalig ca. 3,4 GB - bitte warten)..."; \
  Flags: runhidden waituntilterminated

; 5. JARVIS starten
Filename: "{app}\{#AppExeName}"; \
  Description: "JARVIS jetzt starten"; \
  Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\.venv"
Type: filesandordirs; Name: "{app}\data"
Type: filesandordirs; Name: "{app}\logs"
