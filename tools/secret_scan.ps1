$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$Patterns = @(
  "github_pat_[A-Za-z0-9_]{20,}",
  "ghp_[A-Za-z0-9_]{20,}",
  "sk-[A-Za-z0-9_-]{20,}",
  "(?i)(api[_ -]?key|token|secret|password|client_secret|private_key|bot[_ -]?token)\s*[:=]\s*['""]?[A-Za-z0-9_\-]{12,}",
  "-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"
)

$IgnorePathFragments = @(
  "\output\",
  "\node_modules\",
  "\.git\"
)

$Files = Get-ChildItem -LiteralPath $Root -Recurse -File -Force |
  Where-Object {
    $path = $_.FullName
    -not ($IgnorePathFragments | Where-Object { $path.Contains($_) })
  }

$Findings = @()
foreach ($file in $Files) {
  foreach ($pattern in $Patterns) {
    $matches = Select-String -LiteralPath $file.FullName -Pattern $pattern -CaseSensitive:$false -ErrorAction SilentlyContinue
    foreach ($match in $matches) {
      $Findings += [PSCustomObject]@{
        File = $file.FullName.Substring($Root.Length + 1)
        Line = $match.LineNumber
      Pattern = $pattern
        Text = $match.Line.Trim()
      }
    }
  }
}

if ($Findings.Count -gt 0) {
  Write-Host "Potential sensitive strings found:" -ForegroundColor Yellow
  $Findings | Format-Table -AutoSize
  Write-Host "Review whether these are documentation mentions or real secrets." -ForegroundColor Yellow
  exit 0
}

Write-Host "No sensitive strings found." -ForegroundColor Green
