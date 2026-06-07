$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$Repo = "Evgeniy-Mikhailove/exosales-sales-assistant"
$RepoUrl = "https://github.com/$Repo"

Set-Location $Root

function Invoke-QuietProcess {
  param(
    [string]$FilePath,
    [string]$Arguments
  )
  $stdout = Join-Path $env:TEMP ("exo-" + [guid]::NewGuid().ToString() + ".out")
  $stderr = Join-Path $env:TEMP ("exo-" + [guid]::NewGuid().ToString() + ".err")
  try {
    $process = Start-Process -FilePath $FilePath -ArgumentList $Arguments -Wait -PassThru -WindowStyle Hidden -RedirectStandardOutput $stdout -RedirectStandardError $stderr
    return $process.ExitCode
  } finally {
    Remove-Item -LiteralPath $stdout, $stderr -ErrorAction SilentlyContinue
  }
}

if (-not (Get-Command gh -ErrorAction SilentlyContinue)) {
  throw "GitHub CLI is not installed. Install gh first: https://cli.github.com/"
}

$authExitCode = Invoke-QuietProcess -FilePath "gh" -Arguments "auth status"
if ($authExitCode -ne 0) {
  Write-Host "GitHub CLI is not authenticated." -ForegroundColor Yellow
  Write-Host "Run this command and repeat publication:" -ForegroundColor Yellow
  Write-Host "gh auth login" -ForegroundColor Cyan
  exit 1
}

if (-not (Test-Path -LiteralPath ".git")) {
  git init -b main
}

$status = git status --porcelain
if ($status) {
  git add -A
  git commit -m "Update ExoSales product release"
}

$repoExistsExitCode = Invoke-QuietProcess -FilePath "gh" -Arguments "repo view $Repo"
if ($repoExistsExitCode -ne 0) {
  gh repo create $Repo --public --source . --remote origin --push
} else {
  $remote = git remote get-url origin 2>$null
  if (-not $remote) {
    git remote add origin "$RepoUrl.git"
  }
  git push -u origin main
}

Write-Host "Published:" -ForegroundColor Green
Write-Host $RepoUrl
