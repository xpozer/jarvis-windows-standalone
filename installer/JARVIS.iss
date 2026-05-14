; JARVIS Windows Standalone — Inno Setup Installer Spec
; Build: iscc installer/JARVIS.iss
; Requires: Inno Setup 6+ from https://jrsoftware.org/isinfo.php

#define AppName "JARVIS"
#define AppVersion "6.6.0"
#define AppPublisher "Julien"
#define AppURL "https://github.com/xpozer/jarvis-windows-standalone"
#define AppExeName "START_JARVIS.bat"

[Setup]
AppId={{B4A1C2D3-E5F6-7890-ABCD-EF1234567890}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisherURL={#AppURL}
AppSupportURL={#AppURL}/issues
AppUpdatesURL={#AppURL}/releases
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
AllowNoIcons=yes
OutputDir=release
OutputBaseFilename=JARVIS-Setup-{#AppVersion}
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
SetupIconFile=frontend\public\favicon.ico
UninstallDisplayIcon={app}\frontend\public\favicon.ico

[Languages]
Name: "german";  MessagesFile: "compiler:Languages\German.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
; Backend
Source: "backend\*"; DestDir: "{app}\backend"; Flags: ignoreversion recursesubdirs createallsubdirs
; Frontend build
Source: "frontend\dist\*"; DestDir: "{app}\frontend\dist"; Flags: ignoreversion recursesubdirs createallsubdirs
; Config
Source: ".env.example"; DestDir: "{app}"; Flags: ignoreversion
Source: ".mcp.json";    DestDir: "{app}"; Flags: ignoreversion
; Scripts (legacy, kept for reference)
Source: "START_JARVIS.bat";    DestDir: "{app}"; Flags: ignoreversion
Source: "REPAIR.bat";          DestDir: "{app}"; Flags: ignoreversion
; pyproject
Source: "pyproject.toml"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#AppName}";              Filename: "{app}\{#AppExeName}"
Name: "{group}\{#AppName} Diagnose";     Filename: "{app}\REPAIR.bat"
Name: "{group}\{cm:UninstallProgram,{#AppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppName}";        Filename: "{app}\{#AppExeName}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(AppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[Code]
function InitializeSetup(): Boolean;
begin
  Result := True;
end;
