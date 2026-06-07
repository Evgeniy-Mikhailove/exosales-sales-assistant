$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$Port = 8097
$LocalUrl = "http://127.0.0.1:$Port"
$ServerOut = Join-Path $Root "server.stdout.log"
$ServerErr = Join-Path $Root "server.stderr.log"
$TunnelOut = Join-Path $Root "public-tunnel.stdout.log"
$TunnelErr = Join-Path $Root "public-tunnel.stderr.log"
$PublicUrlFile = Join-Path $Root "public-url.txt"

Set-Location $Root

function Test-PortListening {
  return [bool](Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue)
}

function Get-CloudflaredPath {
  $existing = Get-Command cloudflared -ErrorAction SilentlyContinue
  if ($existing) {
    return $existing.Source
  }

  $cacheDir = Join-Path $env:LOCALAPPDATA "ExoSales\cloudflared"
  $exe = Join-Path $cacheDir "cloudflared.exe"
  if (Test-Path -LiteralPath $exe) {
    return $exe
  }

  New-Item -ItemType Directory -Force -Path $cacheDir | Out-Null
  $url = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe"
  Write-Host "Downloading cloudflared..." -ForegroundColor Cyan
  Invoke-WebRequest -Uri $url -OutFile $exe
  return $exe
}

function Read-PublicUrl {
  $text = ""
  foreach ($file in @($TunnelOut, $TunnelErr, $PublicUrlFile)) {
    if (Test-Path -LiteralPath $file) {
      $text += "`n" + (Get-Content -LiteralPath $file -Raw -ErrorAction SilentlyContinue)
    }
  }
  $match = [regex]::Match($text, "https://[a-z0-9-]+\.trycloudflare\.com")
  if ($match.Success) {
    return $match.Value
  }
  return $null
}

if (-not (Test-PortListening)) {
  Write-Host "Starting local ExoSales server..." -ForegroundColor Cyan
  Start-Process -FilePath "python" -ArgumentList ".\app\server.py" -WorkingDirectory $Root -WindowStyle Hidden -RedirectStandardOutput $ServerOut -RedirectStandardError $ServerErr | Out-Null

  $ready = $false
  foreach ($i in 1..20) {
    Start-Sleep -Milliseconds 500
    if (Test-PortListening) {
      $ready = $true
      break
    }
  }
  if (-not $ready) {
    throw "Local ExoSales server did not start. Check $ServerErr"
  }
}

$cloudflared = Get-CloudflaredPath
$existingTunnel = Get-CimInstance Win32_Process |
  Where-Object { $_.Name -eq "cloudflared.exe" -and $_.CommandLine -match "8097" } |
  Select-Object -First 1

if (-not $existingTunnel) {
  Remove-Item -LiteralPath $TunnelOut, $TunnelErr -ErrorAction SilentlyContinue
  Write-Host "Starting public tunnel..." -ForegroundColor Cyan
  Start-Process -FilePath $cloudflared -ArgumentList "tunnel --url $LocalUrl --no-autoupdate" -WorkingDirectory $Root -WindowStyle Hidden -RedirectStandardOutput $TunnelOut -RedirectStandardError $TunnelErr | Out-Null
}

$publicUrl = $null
foreach ($i in 1..60) {
  Start-Sleep -Milliseconds 500
  $publicUrl = Read-PublicUrl
  if ($publicUrl) {
    break
  }
}

if (-not $publicUrl) {
  throw "Public URL was not created. Check $TunnelErr"
}

Set-Content -LiteralPath $PublicUrlFile -Value $publicUrl -Encoding UTF8

Write-Host ""
Write-Host "Public ExoSales URL:" -ForegroundColor Green
Write-Host $publicUrl
Write-Output "Public ExoSales URL: $publicUrl"
Write-Host ""
Write-Host "Keep this terminal, local server and cloudflared process running while sharing the link." -ForegroundColor Yellow
