$ErrorActionPreference = "Stop"

$Port = 8097
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)

$cloudflared = Get-CimInstance Win32_Process |
  Where-Object { $_.Name -eq "cloudflared.exe" -and $_.CommandLine -match "$Port" }

foreach ($process in $cloudflared) {
  Stop-Process -Id $process.ProcessId -Force
  Write-Host "Stopped cloudflared PID $($process.ProcessId)" -ForegroundColor Yellow
}

$listeners = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
foreach ($listener in $listeners) {
  $proc = Get-CimInstance Win32_Process -Filter "ProcessId = $($listener.OwningProcess)" -ErrorAction SilentlyContinue
  if ($proc -and $proc.CommandLine -match [regex]::Escape($Root)) {
    Stop-Process -Id $listener.OwningProcess -Force
    Write-Host "Stopped ExoSales server PID $($listener.OwningProcess)" -ForegroundColor Yellow
  }
}

Write-Host "Public ExoSales tunnel stopped." -ForegroundColor Green
