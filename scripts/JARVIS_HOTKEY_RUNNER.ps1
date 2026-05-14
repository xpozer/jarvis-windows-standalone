param(
    [string]$ApiBase = "http://127.0.0.1:8000",
    [string]$Combo = "Ctrl+Alt+Space",
    [int]$PollSeconds = 2
)

$ErrorActionPreference = "Stop"

function Write-JarvisLog {
    param([string]$Message)
    $stamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    Write-Host "[$stamp] $Message"
}

function Invoke-JarvisSignal {
    param([string]$Source)
    $uri = "$ApiBase/dictation/hotkey-runner/signal"
    $body = @{ source = $Source } | ConvertTo-Json -Compress
    Invoke-RestMethod -Method Post -Uri $uri -ContentType "application/json" -Body $body | Out-Null
}

function Start-JarvisRunner {
    $uri = "$ApiBase/dictation/hotkey-runner/start"
    Invoke-RestMethod -Method Post -Uri $uri | Out-Null
}

function Stop-JarvisRunner {
    $uri = "$ApiBase/dictation/hotkey-runner/stop"
    Invoke-RestMethod -Method Post -Uri $uri | Out-Null
}

Write-JarvisLog "JARVIS Hotkey Runner skeleton started."
Write-JarvisLog "API: $ApiBase"
Write-JarvisLog "Configured combo: $Combo"
Write-JarvisLog "Safety: this skeleton does not install a low-level keyboard hook yet."
Write-JarvisLog "Use ENTER to send a safe hotkey signal. Use CTRL+C to exit."

try {
    Start-JarvisRunner
    while ($true) {
        $input = Read-Host "Press ENTER to simulate $Combo, or type q to quit"
        if ($input -eq "q") { break }
        Invoke-JarvisSignal -Source "windows_hotkey_runner_skeleton"
        Write-JarvisLog "Signal sent to JARVIS."
        Start-Sleep -Seconds $PollSeconds
    }
}
finally {
    try { Stop-JarvisRunner } catch { }
    Write-JarvisLog "JARVIS Hotkey Runner skeleton stopped."
}
