$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

Write-Host "ExoSales bootstrap" -ForegroundColor Cyan
Write-Host "Project root: $Root"

Write-Host "`nPython:"
python --version

Write-Host "`nNode.js:"
if (Get-Command node -ErrorAction SilentlyContinue) {
  node --version
} else {
  Write-Host "Node.js not found. It is only needed for screenshot automation." -ForegroundColor Yellow
}

Write-Host "`nRequired Python packages:"
Write-Host "No external packages required. The app uses Python standard library only."

Write-Host "`nSecret scan:"
powershell -ExecutionPolicy Bypass -File .\tools\secret_scan.ps1

Write-Host "`nBootstrap complete." -ForegroundColor Green
