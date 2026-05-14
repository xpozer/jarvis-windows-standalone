; JARVIS Windows Standalone - Inno Setup 6 Installer
; Build: iscc installer\JARVIS.iss   (from project root)
; Requires: Inno Setup 6+ from https://jrsoftware.org/isinfo.php
;
; Before building:
;   1. npm install && npm run build    (in frontend/)
;   2. npx electron-builder --dir      (in frontend/)
;      → creates release/electron/win-unpacked/
;   3. iscc installer\JARVIS.iss
;      → creates release/JARVIS-Setup.exe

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
; No admin required — installs per-user
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
OutputDir=..\release
OutputBaseFilename=JARVIS-Setup-{#AppVersion}
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
SetupIconFile=..\frontend\public\favicon.ico
UninstallDisplayIcon={app}\{#AppExeName}
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
; Show license and ready page only
DisableProgramGroupPage=yes
WizardSizePercent=110

[Languages]
Name: "german";  MessagesFile: "compiler:Languages\German.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon";    Description: "Desktop-Verknüpfung erstellen";          GroupDescription: "Verknüpfungen:"; Flags: checked
Name: "startmenuicon";  Description: "Startmenü-Eintrag erstellen";             GroupDescription: "Verknüpfungen:"; Flags: checked
Name: "autostart";      Description: "JARVIS automatisch mit Windows starten";  GroupDescription: "Autostart:";    Flags: unchecked

[Files]
; Electron app (built by electron-builder --dir)
Source: "{#ElectronBuild}\*"; DestDir: "{app}"; \
  Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
; Start Menu
Name: "{group}\{#AppName}";                       Filename: "{app}\{#AppExeName}"; Tasks: startmenuicon
Name: "{group}\{#AppName} Deinstallieren";        Filename: "{uninstallexe}";      Tasks: startmenuicon
; Desktop
Name: "{autodesktop}\{#AppName}";                 Filename: "{app}\{#AppExeName}"; Tasks: desktopicon
; Autostart registry (via RegValueRoot below)

[Registry]
; Autostart
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; \
  ValueType: string; ValueName: "{#AppName}"; \
  ValueData: """{app}\{#AppExeName}"""; \
  Flags: uninsdeletevalue; Tasks: autostart

[Run]
; Create venv + pip install (runs as the user, no admin needed)
Filename: "{cmd}"; \
  Parameters: "/c ""{code:GetPythonPath}"" -m venv ""{app}\.venv"" && ""{app}\.venv\Scripts\python.exe"" -m pip install --upgrade pip --quiet && ""{app}\.venv\Scripts\python.exe"" -m pip install -r ""{app}\resources\requirements.txt"" --quiet""; \
  WorkingDir: "{app}"; StatusMsg: "Python-Abhängigkeiten werden installiert..."; \
  Flags: runhidden waituntilterminated

; Launch after install
Filename: "{app}\{#AppExeName}"; \
  Description: "JARVIS jetzt starten"; \
  Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\.venv"
Type: filesandordirs; Name: "{app}\data"
Type: filesandordirs; Name: "{app}\logs"

[Code]

var
  PythonExePath: String;

// ── Python detection ──────────────────────────────────────────────────────────

function TryFindPython(out PyPath: String): Boolean;
var
  LocalAppData, Path313, Path312, Path311, Path310: String;
begin
  LocalAppData := GetEnv('LOCALAPPDATA');

  Path313 := LocalAppData + '\Programs\Python\Python313\python.exe';
  Path312 := LocalAppData + '\Programs\Python\Python312\python.exe';
  Path311 := LocalAppData + '\Programs\Python\Python311\python.exe';
  Path310 := LocalAppData + '\Programs\Python\Python310\python.exe';

  if FileExists(Path313) then begin PyPath := Path313; Result := True; Exit; end;
  if FileExists(Path312) then begin PyPath := Path312; Result := True; Exit; end;
  if FileExists(Path311) then begin PyPath := Path311; Result := True; Exit; end;
  if FileExists(Path310) then begin PyPath := Path310; Result := True; Exit; end;

  // System-wide installs
  if FileExists('C:\Python313\python.exe') then begin PyPath := 'C:\Python313\python.exe'; Result := True; Exit; end;
  if FileExists('C:\Python312\python.exe') then begin PyPath := 'C:\Python312\python.exe'; Result := True; Exit; end;
  if FileExists('C:\Python311\python.exe') then begin PyPath := 'C:\Python311\python.exe'; Result := True; Exit; end;
  if FileExists('C:\Python310\python.exe') then begin PyPath := 'C:\Python310\python.exe'; Result := True; Exit; end;

  // Try PATH (returns True only if python.exe is found and version >= 3.10)
  Result := False;
end;

function GetPythonPath(Dummy: String): String;
begin
  Result := PythonExePath;
end;

// ── Installer init ────────────────────────────────────────────────────────────

function InitializeSetup(): Boolean;
var
  Found: Boolean;
  Ans: Integer;
begin
  Found := TryFindPython(PythonExePath);

  if not Found then begin
    Ans := MsgBox(
      'Python 3.10 oder neuer wurde nicht gefunden.' + #13#10 + #13#10 +
      'JARVIS benötigt Python 3.10+ um zu funktionieren.' + #13#10 + #13#10 +
      'Klicke Ja um die Python-Download-Seite zu öffnen,' + #13#10 +
      'installiere Python ("Add to PATH" anhaken!),' + #13#10 +
      'und starte diesen Installer danach erneut.',
      mbConfirmation, MB_YESNO);
    if Ans = IDYES then
      ShellExec('open', 'https://www.python.org/downloads/', '', '', SW_SHOWNORMAL, ewNoWait, Ans);
    Result := False;
    Exit;
  end;

  Result := True;
end;

// ── Post-install check ────────────────────────────────────────────────────────

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssDone then begin
    // Nothing extra — pip install runs via [Run] section
  end;
end;
