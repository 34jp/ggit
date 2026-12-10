# ggit installer for Windows
# Checks Python, installs git + GitHub CLI with winget, then installs g.

function Have($cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }

Write-Host "ggit installer (Windows)"
Write-Host ""

# ---------------------------------------------------------------- Python
$py = $null
foreach ($p in @("python", "py")) {
  if (Have $p) {
    $v = & $p -c "import sys; print(sys.version_info[0])" 2>$null
    if ($v -eq "3") { $py = $p; break }
  }
}
if (-not $py) {
  Write-Host "If you do not have Python, you will need to download Python from https://www.python.org/downloads/ first."
  Write-Host "Tick 'Add python.exe to PATH' in the installer, then run this script again."
  exit 1
}

# ---------------------------------------------------------------- git + gh
$missing = @()
if (-not (Have "git")) { $missing += "Git.Git" }
if (-not (Have "gh"))  { $missing += "GitHub.cli" }
if ($missing.Count -gt 0) {
  if (Have "winget") {
    foreach ($id in $missing) {
      Write-Host "Installing $id ..."
      winget install --id $id -e --accept-source-agreements --accept-package-agreements
    }
    Write-Host "Open a NEW terminal after this so git and gh are found."
  } else {
    Write-Host "Please install these first:"
    Write-Host "  git:        https://git-scm.com/download/win"
    Write-Host "  GitHub CLI: https://cli.github.com"
    exit 1
  }
}

# ---------------------------------------------------------------- g
$dest = "$env:LOCALAPPDATA\ggit"
New-Item -ItemType Directory -Force -Path $dest | Out-Null
Copy-Item "$PSScriptRoot\g.py" $dest -Force
Set-Content -Path "$dest\g.bat" -Value "@$py `"%~dp0g.py`" %*" -Encoding ASCII
$path = [Environment]::GetEnvironmentVariable("Path", "User")
if ($path -notlike "*$dest*") {
  [Environment]::SetEnvironmentVariable("Path", "$path;$dest", "User")
}

Write-Host ""
Write-Host "Done. Open a new terminal, then:"
Write-Host "  gh auth login   (once, to connect GitHub)"
Write-Host "  g version"
