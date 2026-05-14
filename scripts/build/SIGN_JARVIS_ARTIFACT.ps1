param(
  [Parameter(Mandatory = $true)]
  [string]$Path,
  [string]$CertificateThumbprint = $env:JARVIS_SIGN_CERT_THUMBPRINT,
  [string]$TimestampServer = "http://timestamp.digicert.com"
)

$ErrorActionPreference = "Stop"

if(-not (Test-Path $Path -PathType Leaf)){
  throw "Artifact not found: $Path"
}

if(-not $CertificateThumbprint){
  throw "Certificate thumbprint missing. Set JARVIS_SIGN_CERT_THUMBPRINT or pass -CertificateThumbprint."
}

$signtool = Get-Command signtool.exe -ErrorAction SilentlyContinue
if(-not $signtool){
  $candidates = @(
    "${env:ProgramFiles(x86)}\Windows Kits\10\bin",
    "${env:ProgramFiles}\Windows Kits\10\bin"
  ) | Where-Object { $_ -and (Test-Path $_) }

  foreach($base in $candidates){
    $found = Get-ChildItem -Path $base -Recurse -Filter signtool.exe -ErrorAction SilentlyContinue |
      Sort-Object FullName -Descending |
      Select-Object -First 1
    if($found){
      $signtool = $found
      break
    }
  }
}

if(-not $signtool){
  throw "signtool.exe not found. Install the Windows SDK to sign artifacts."
}

Write-Host "Signing: $Path" -ForegroundColor Cyan
Write-Host "Certificate: $CertificateThumbprint" -ForegroundColor Cyan
Write-Host "Timestamp: $TimestampServer" -ForegroundColor Cyan

& $signtool.Source sign /fd SHA256 /tr $TimestampServer /td SHA256 /sha1 $CertificateThumbprint $Path
& $signtool.Source verify /pa /v $Path

Write-Host "Signed successfully: $Path" -ForegroundColor Green
