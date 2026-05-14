param(
  [string]$Configuration = "Release",
  [switch]$SkipExeBuild,
  [switch]$SkipInstallerBuild,
  [switch]$SkipFrontendBuild,
  [switch]$Sign,
  [string]$CertificateThumbprint = $env:JARVIS_SIGN_CERT_THUMBPRINT,
  [string]$TimestampServer = "http://timestamp.digicert.com",
  [string]$ReleaseDir = "release"
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

$Root = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$DistPath = Join-Path $Root "dist"
$ReleasePath = Join-Path $Root $ReleaseDir
$InstallerScript = Join-Path $Root "installer\inno\JARVIS.iss"
$ExePath = Join-Path $DistPath "JARVIS.exe"

function Write-Step {
  param([string]$Message)
  Write-Host ""
  Write-Host "==> $Message" -ForegroundColor Cyan
}

function Invoke-FrontendBuild {
  if($SkipFrontendBuild){ return }
  $frontend = Join-Path $Root "frontend"
  if(-not (Test-Path (Join-Path $frontend "package.json"))){ return }

  Push-Location $frontend
  try {
    if(Test-Path "package-lock.json"){ npm ci } else { npm install }
    npm run build
  } finally {
    Pop-Location
  }
}

function Get-InnoCompiler {
  $command = Get-Command ISCC.exe -ErrorAction SilentlyContinue
  if($command){ return $command.Source }

  $candidates = @(
    "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
    "${env:ProgramFiles}\Inno Setup 6\ISCC.exe"
  )
  foreach($candidate in $candidates){
    if($candidate -and (Test-Path $candidate -PathType Leaf)){ return $candidate }
  }

  throw "ISCC.exe not found. Install Inno Setup 6 or add it to PATH."
}

Write-Host "JARVIS Installer Build" -ForegroundColor Cyan
Write-Host "Root: $Root" -ForegroundColor DarkGray
Write-Host "Configuration: $Configuration" -ForegroundColor DarkGray

New-Item -ItemType Directory -Force -Path $DistPath, $ReleasePath | Out-Null

Invoke-FrontendBuild

if(-not $SkipExeBuild){
  Write-Step "Installing desktop build dependencies"
  python -m pip install --upgrade pip
  pip install -e ".[desktop]"

  Write-Step "Building JARVIS.exe with PyInstaller"
  python -m PyInstaller scripts\build\JARVIS_DESKTOP_APP.spec --clean --noconfirm
}

if(-not (Test-Path $ExePath -PathType Leaf)){
  throw "Desktop executable missing: $ExePath"
}

if($Sign){
  Write-Step "Signing JARVIS.exe"
  & (Join-Path $PSScriptRoot "SIGN_JARVIS_ARTIFACT.ps1") -Path $ExePath -CertificateThumbprint $CertificateThumbprint -TimestampServer $TimestampServer
}

if(-not $SkipInstallerBuild){
  Write-Step "Building installer with Inno Setup"
  $iscc = Get-InnoCompiler
  & $iscc "/DSourceDir=$DistPath" "/DOutputDir=$ReleasePath" $InstallerScript

  $installer = Get-ChildItem -Path $ReleasePath -Filter "JARVIS-Setup-*.exe" |
    Sort-Object LastWriteTime -Descending |
    Select-Object -First 1

  if(-not $installer){
    throw "Installer build finished without creating JARVIS-Setup-*.exe"
  }

  if($Sign){
    Write-Step "Signing installer"
    & (Join-Path $PSScriptRoot "SIGN_JARVIS_ARTIFACT.ps1") -Path $installer.FullName -CertificateThumbprint $CertificateThumbprint -TimestampServer $TimestampServer
  }

  Write-Host "Installer:   $($installer.FullName)" -ForegroundColor Green
}

Write-Host "Desktop EXE: $ExePath" -ForegroundColor Green
