param(
    [string]$Configuration = "Release",
    [switch]$SkipExeBuild,
    [switch]$SkipInstallerBuild,
    [switch]$Sign,
    [string]$CertificateThumbprint = $env:JARVIS_SIGN_CERT_THUMBPRINT,
    [string]$TimestampServer = "http://timestamp.digicert.com"
)

$ErrorActionPreference = "Stop"
$Root = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$DistDir = Join-Path $Root "dist"
$ReleaseDir = Join-Path $Root "release"
$SpecFile = Join-Path $Root "scripts\build\JARVIS_DESKTOP_APP.spec"
$InnoScript = Join-Path $Root "installer\inno\JARVIS.iss"
$InnoCompiler = "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe"
if (-not (Test-Path $InnoCompiler)) {
    $InnoCompiler = "${env:ProgramFiles}\Inno Setup 6\ISCC.exe"
}

function Write-Step {
    param([string]$Message)
    Write-Host ""
    Write-Host "==> $Message" -ForegroundColor Cyan
}

function Assert-Command {
    param([string]$CommandName, [string]$Hint)
    if (-not (Get-Command $CommandName -ErrorAction SilentlyContinue)) {
        throw "$CommandName was not found. $Hint"
    }
}

New-Item -ItemType Directory -Force -Path $DistDir | Out-Null
New-Item -ItemType Directory -Force -Path $ReleaseDir | Out-Null

Write-Step "Checking Python environment"
Assert-Command "python" "Install Python 3.11 or 3.12 and activate the project virtual environment."
python --version

if (-not $SkipExeBuild) {
    Write-Step "Installing desktop build dependencies"
    python -m pip install --upgrade pip
    python -m pip install -e ".[desktop]"

    Write-Step "Building JARVIS.exe with PyInstaller"
    python -m PyInstaller $SpecFile --clean --noconfirm

    $Exe = Join-Path $DistDir "JARVIS.exe"
    if (-not (Test-Path $Exe)) {
        throw "Expected executable was not created: $Exe"
    }

    Write-Host "Built executable: $Exe" -ForegroundColor Green

    if ($Sign) {
        Write-Step "Signing JARVIS.exe"
        & (Join-Path $Root "scripts\build\SIGN_JARVIS_ARTIFACT.ps1") -Path $Exe -CertificateThumbprint $CertificateThumbprint -TimestampServer $TimestampServer
    }
}

if (-not $SkipInstallerBuild) {
    Write-Step "Checking Inno Setup"
    if (-not (Test-Path $InnoCompiler)) {
        throw "Inno Setup compiler not found. Install Inno Setup 6: https://jrsoftware.org/isinfo.php"
    }

    Write-Step "Building installer"
    & $InnoCompiler $InnoScript "/DSourceDir=$DistDir" "/DOutputDir=$ReleaseDir"

    $Installer = Get-ChildItem $ReleaseDir -Filter "JARVIS-Setup-*.exe" | Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if (-not $Installer) {
        throw "Installer was not created in $ReleaseDir"
    }

    Write-Host "Built installer: $($Installer.FullName)" -ForegroundColor Green

    if ($Sign) {
        Write-Step "Signing installer"
        & (Join-Path $Root "scripts\build\SIGN_JARVIS_ARTIFACT.ps1") -Path $Installer.FullName -CertificateThumbprint $CertificateThumbprint -TimestampServer $TimestampServer
    }
}

Write-Step "Build complete"
Write-Host "Output directory: $ReleaseDir" -ForegroundColor Green
