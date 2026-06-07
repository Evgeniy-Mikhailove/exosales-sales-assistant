$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

Write-Host "Starting ExoSales..." -ForegroundColor Cyan
Write-Host "Open: http://127.0.0.1:8097"
python .\app\server.py
