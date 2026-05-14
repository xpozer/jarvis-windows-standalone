param(
    [Parameter(Mandatory = $true)]
    [string]$Path,
    [string]$CertificateThumbprint = $env:JARVIS_SIGN_CERT_THUMBPRINT,
    [string]$TimestampServer = "http://timestamp.digicert.com"
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $Path)) {
    throw "File does not exist: $Path"
}

if ([string]::IsNullOrWhiteSpace($CertificateThumbprint)) {
    throw "Certificate thumbprint is required. Set JARVIS_SIGN_CERT_THUMBPRINT or pass -CertificateThumbprint."
}

$Signtool = Get-ChildItem "${env:ProgramFiles(x86)}\Windows Kits\10\bin" -Recurse -Filter signtool.exe -ErrorAction SilentlyContinue |
    Sort-Object FullName -Descending |
    Select-Object -First 1

if (-not $Signtool) {
    $Signtool = Get-ChildItem "${env:ProgramFiles}\Windows Kits\10\bin" -Recurse -Filter signtool.exe -ErrorAction SilentlyContinue |
        Sort-Object FullName -Descending |
        Select-Object -First 1
}

if (-not $Signtool) {
    throw "signtool.exe was not found. Install Windows SDK."
}

Write-Host "Signing: $Path" -ForegroundColor Cyan
Write-Host "Certificate: $CertificateThumbprint" -ForegroundColor Cyan
Write-Host "Timestamp: $TimestampServer" -ForegroundColor Cyan

& $Signtool.FullName sign /fd SHA256 /tr $TimestampServer /td SHA256 /sha1 $CertificateThumbprint $Path

Write-Host "Signature verification" -ForegroundColor Cyan
& $Signtool.FullName verify /pa /v $Path

Write-Host "Signed successfully: $Path" -ForegroundColor Green
