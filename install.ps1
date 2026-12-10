# ggit installer fuer Windows
$dest = "$env:LOCALAPPDATA\ggit"
New-Item -ItemType Directory -Force -Path $dest | Out-Null
Copy-Item "$PSScriptRoot\g.py" $dest -Force
Set-Content -Path "$dest\g.bat" -Value '@python "%~dp0g.py" %*' -Encoding ASCII
$path = [Environment]::GetEnvironmentVariable("Path", "User")
if ($path -notlike "*$dest*") {
  [Environment]::SetEnvironmentVariable("Path", "$path;$dest", "User")
}
Write-Host "g installiert. Neues Terminal oeffnen, dann: g version"
